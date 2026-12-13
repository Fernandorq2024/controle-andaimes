# Meu Lar — Orçamento Familiar

Módulo inicial do aplicativo de orçamento doméstico, mantido temporariamente neste repositório.

## Escopo da prévia
- Painel mensal com receitas, despesas, saldo e percentual que sobrou.
- Lançamento de receitas e despesas com categoria, data, forma de pagamento e responsável.
- Cadastro básico de vários cartões.
- Layout responsivo para celular e computador.

## Como testar
Abra `index.html` em um navegador. Os registros desta prévia ficam no `localStorage` do navegador utilizado.

## Limitações importantes
Esta é somente uma primeira prévia funcional no navegador. Os dados **não são sincronizados entre dispositivos**, não há login real nem banco de dados compartilhado. Não inserir dados bancários ou informações pessoais reais nesta versão. Para uso familiar em mais de um celular, a próxima etapa é implementar autenticação, banco de dados e regras de acesso por família (por exemplo, Supabase).

## Próximas etapas
1. Criar autenticação individual e convite de integrantes.
2. Persistir os dados em banco compartilhado, com isolamento por família.
3. Implementar faturas, compras parceladas, fechamento e vencimento dos cartões.
4. Incluir orçamento por categoria, metas de economia e relatórios comparativos.
5. Migrar o projeto para repositório privado próprio quando estiver disponível.
