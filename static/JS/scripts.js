document.querySelectorAll('.btn-animated').forEach(button => {
    button.addEventListener('click', () => {
        button.classList.add('shadow');
        setTimeout(() => button.classList.remove('shadow'), 200);
    });
});

console.log("Scripts carregados!");