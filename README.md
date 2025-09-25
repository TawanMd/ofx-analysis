# Analisador de Extrato OFX 📄

Uma aplicação de desktop simples e com visual moderno para analisar e visualizar extratos bancários no formato OFX.

## 📜 Descrição

Este projeto foi criado para facilitar a visualização de transações financeiras a partir de arquivos de extrato `.ofx`, que são comumente fornecidos por bancos. A interface gráfica permite que o usuário carregue um arquivo OFX e veja todas as transações de forma clara e organizada, além de um resumo financeiro do período.

## ✨ Recursos

-   **Interface Gráfica Moderna**: Utiliza o tema `sv-ttk` para uma aparência mais agradável.
-   **Seleção de Arquivo**: Carregue facilmente seus arquivos `.ofx` através de um seletor de arquivos.
-   **Visualização de Transações**: As transações são exibidas em uma tabela com data, descrição, valor e tipo (Crédito ou Débito).
-   **Dados da Conta**: Exibe informações básicas da conta, como banco, agência e número da conta.
-   **Resumo Financeiro**: Mostra o total de créditos, débitos e o saldo final do período analisado.
-   **Cores Diferenciadas**: Transações de crédito são exibidas em verde e débitos em vermelho para fácil identificação.
-   **Tradução de Descrições**: Converte algumas descrições padrão de transações para um formato mais legível.

## 🚀 Como Usar

1.  **Clone o repositório:**
    ```bash
    git clone https://github.com/TawanMd/ofx-analysis.git
    ```
2.  **Navegue até o diretório do projeto:**
    ```bash
    cd ofx-analysis
    ```
3.  **Instale as dependências:**
    ```bash
    pip install sv-ttk
    ```
4.  **Execute a aplicação:**
    ```bash
    python analisador_ofx_moderno.py
    ```
5.  Clique no botão **"Selecionar Arquivo OFX"** e escolha o seu extrato.

## 🛠️ Tecnologias Utilizadas

-   **Python 3**: Linguagem de programação principal.
-   **Tkinter**: Biblioteca padrão do Python para a criação de interfaces gráficas.
-   **sv-ttk**: Tema para modernizar a aparência de aplicações Tkinter.
