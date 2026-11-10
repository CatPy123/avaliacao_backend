# Framework Blueprint


# a prova pratica sera cobrada o github 

# vai ter que estar organizada como esse repositorio










### Uma promessa (ou promise, em inglês) em Ciência da Computação é um objeto que representa o resultado futuro de uma operação assíncrona — ou seja, um valor que ainda não está pronto, mas que deve estar disponível em algum momento.
Embora sejam um conceito de sincronização e fluxo de controle (muito comum em linguagens como JavaScript) e não uma estrutura de dados clássica (como listas, pilhas ou árvores), as promessas guardam um estado e podem ser organizadas ou gerenciadas em coleções.

O que é uma Promessa

• Proxy de valor: Ela age como um "substituto" para um dado que ainda vai chegar (por exemplo, uma resposta de uma API ou a leitura de um arquivo).
• Estados possíveis: Uma promessa passa por três fases no ciclo de vida:
	1. Pendente (pending): O estado inicial; a operação ainda está rodando.
	2. Resolvida (fulfilled): A operação terminou com sucesso e o valor está disponível.
	3. Rejeitada (rejected): Acorreu um erro durante o processo.

Como funcionam na prática (Exemplo em JavaScript)

Para criar ou consumir uma promessa, utiliza-se a estrutura nativa da linguagem:
javascript
```
const minhaPromessa = new Promise((resolve, reject) => {
  setTimeout(() => {
    const sucesso = true;
    if (sucesso) {
      resolve("Dados carregados com sucesso!");
    } else {
      reject("Erro ao carregar dados.");
    }
  }, 2000);
});

minhaPromessa
  .then((resultado) => console.log(resultado))
  .catch((erro) => console.error(erro));
```
