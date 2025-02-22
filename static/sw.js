const CACHE_NAME = 'fast-ternium-v1';
const urlsToCache = [
    '/',
    '/templates/dashboard.html',
    '/templates/cadastro_andaime.html',
    '/templates/cadastro_os.html',
    '/static/manifest.json'
];

self.addEventListener('install', event => {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then(cache => {
                console.log('Caching resources');
                return cache.addAll(urlsToCache);
            })
            .catch(err => console.error('Erro ao cachear:', err))
    );
});

self.addEventListener('fetch', event => {
    if (event.request.method === 'GET') {
        event.respondWith(
            caches.match(event.request)
                .then(response => {
                    if (response) {
                        return response;
                    }
                    return fetch(event.request).then(networkResponse => {
                        if (!networkResponse || networkResponse.status !== 200 || networkResponse.type !== 'basic') {
                            return networkResponse;
                        }
                        const responseToCache = networkResponse.clone();
                        caches.open(CACHE_NAME)
                            .then(cache => cache.put(event.request, responseToCache));
                        return networkResponse;
                    });
                })
                .catch(() => caches.match('/templates/dashboard.html'))
        );
    } else if (event.request.method === 'POST' && navigator.onLine === false) {
        // Armazenar formulários offline em IndexedDB
        event.respondWith(
            caches.match('/templates/offline.html') || new Response('Offline - Dados salvos localmente', { status: 503 })
        );
        event.waitUntil(
            storeOfflineData(event.request)
        );
    }
});

self.addEventListener('activate', event => {
    const cacheWhitelist = [CACHE_NAME];
    event.waitUntil(
        caches.keys().then(cacheNames => {
            return Promise.all(
                cacheNames.map(cacheName => {
                    if (!cacheWhitelist.includes(cacheName)) {
                        return caches.delete(cacheName);
                    }
                })
            );
        })
    );
});

// Função para armazenar dados offline em IndexedDB
function storeOfflineData(request) {
    return request.clone().json().then(data => {
        const dbRequest = indexedDB.open('fast-ternium-db', 1);
        dbRequest.onupgradeneeded = event => {
            const db = event.target.result;
            db.createObjectStore('offlineForms', { keyPath: 'id', autoIncrement: true });
        };
        dbRequest.onsuccess = event => {
            const db = event.target.result;
            const transaction = db.transaction(['offlineForms'], 'readwrite');
            const store = transaction.objectStore('offlineForms');
            store.put({ data: data, timestamp: new Date().toISOString() });
        };
    });
}

// Sincronização quando online
self.addEventListener('online', () => {
    const dbRequest = indexedDB.open('fast-ternium-db', 1);
    dbRequest.onsuccess = event => {
        const db = event.target.result;
        const transaction = db.transaction(['offlineForms'], 'readonly');
        const store = transaction.objectStore('offlineForms');
        const request = store.getAll();
        request.onsuccess = () => {
            request.result.forEach(form => {
                fetch('/', {
                    method: 'POST',
                    body: JSON.stringify(form.data),
                    headers: { 'Content-Type': 'application/json' }
                }).then(() => {
                    const deleteTransaction = db.transaction(['offlineForms'], 'readwrite');
                    const deleteStore = deleteTransaction.objectStore('offlineForms');
                    deleteStore.delete(form.id);
                });
            });
        };
    };
});