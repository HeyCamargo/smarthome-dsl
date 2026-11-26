# SmartHomeDSL 🏠

### Linguagem de Domínio Específico para Automação Residencial

O **SmartHomeDSL** é um projeto acadêmico desenvolvido na disciplina de **Teoria da Computação e Compiladores**, do curso de Engenharia de Computação da Fundação Hermínio Ometto (FHO).

O projeto consiste no desenvolvimento de uma Linguagem de Domínio Específico (DSL) voltada à automação residencial, permitindo definir regras e controlar dispositivos inteligentes por meio de comandos declarativos em português.

A aplicação conta com um compilador próprio, responsável por realizar análises léxicas, sintáticas e semânticas, gerar código Python executável e integrar os resultados a um ambiente de simulação residencial tridimensional.

## ⚙️ Funcionalidades

- Criação de uma linguagem própria para automação residencial.
- Análise léxica utilizando expressões regulares.
- Análise sintática baseada em gramática livre de contexto (GLC).
- Parser ascendente LALR(1).
- Verificação semântica e tabela de símbolos.
- Identificação de erros léxicos, sintáticos e semânticos.
- Geração automática de código Python.
- Execução de regras condicionais envolvendo sensores e atuadores.
- Simulação interativa de dispositivos em ambiente 3D.
- Integração entre compilador Python e interface web.

## 🧠 Tecnologias utilizadas

- **Python:** implementação do compilador.
- **PLY (Python Lex-Yacc):** construção dos analisadores léxico e sintático.
- **HTML5:** estrutura da interface.
- **CSS3:** estilização da aplicação.
- **JavaScript:** lógica e integração da interface.
- **Three.js:** renderização do ambiente residencial 3D.
- **Pyodide:** execução de Python diretamente no navegador.

## 🔄 Arquitetura do compilador

O processo de compilação é dividido nas seguintes etapas:

1. **Análise Léxica:** identificação e classificação dos tokens.
2. **Análise Sintática:** validação da estrutura dos comandos conforme a gramática definida.
3. **Análise Semântica:** verificação de identificadores, tipos de dispositivos e parâmetros.
4. **Geração de Código:** síntese de código Python a partir das instruções validadas.
5. **Execução e Simulação:** processamento das regras e atualização dos dispositivos no ambiente 3D.

## 💡 Exemplo de linguagem

```text
DISPOSITIVO luz_sala TIPO LAMPADA EM sala
DISPOSITIVO sensor_temp TIPO SENSOR_TEMP EM sala

SE sensor_temp > 25 ENTAO
    LIGAR luz_sala COM brilho=100
SENAO
    DESLIGAR luz_sala
```

O compilador interpreta as instruções, verifica sua validade e gera o código correspondente para execução.

## 🎓 Informações acadêmicas

**Instituição:** Fundação Hermínio Ometto (FHO)

**Curso:** Engenharia de Computação

**Disciplina:** Teoria da Computação e Compiladores

**Autores:**
- João Victor Camargo — RA: 113803
- Guilherme Belem — RA: 114031

**Local:** Araras – SP, Brasil

**Ano:** 2026

---

Desenvolvido como projeto acadêmico, explorando conceitos de linguagens formais, autômatos, compiladores e automação residencial.
