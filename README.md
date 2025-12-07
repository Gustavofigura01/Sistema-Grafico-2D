# 🎨 Sistema Gráfico Iterativo 2D

<div align="center">

![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/Tkinter-GUI-FF6F00?style=for-the-badge)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**Sistema completo de computação gráfica 2D com interface moderna**

[Funcionalidades](#-funcionalidades) •
[Instalação](#-instalação) •
[Como Usar](#-como-usar) •
[Arquitetura](#-arquitetura) •
[Exemplos](#-exemplos)

</div>

---

## 📋 Sobre o Projeto

Sistema Gráfico Iterativo 2D desenvolvido como projeto acadêmico para a disciplina de Computação Gráfica na **UTFPR - Campus Toledo**. O sistema implementa conceitos fundamentais de computação gráfica 2D, incluindo estruturas de dados para malhas poligonais, transformações geométricas, viewport e algoritmos de clipping e rasterização.

### 🎯 Objetivos Atendidos

- ✅ Manipulação do formato **Wavefront OBJ** (múltiplos objetos)
- ✅ Transformação de **Viewport** (mundo → tela)
- ✅ Organização em estrutura **Half-Edge**
- ✅ Transformações 2D (translação, rotação, escala, cisalhamento)
- ✅ **Clipping** com Cohen-Sutherland
- ✅ **Rasterização Anti-Aliased** com Xiaolin Wu

---

## ✨ Funcionalidades

### 🖼️ Interface Gráfica
- Tema escuro/claro moderno
- Canvas interativo com pan e zoom
- Lista de objetos com seleção visual
- Painel de informações em tempo real

### 📂 Gerenciamento de Arquivos
- Importação de arquivos `.obj` (Wavefront)
- Suporte a múltiplos objetos no mesmo arquivo
- Exportação de cenas modificadas

### 🔄 Transformações Geométricas
| Transformação | Tecla | Descrição |
|---------------|-------|-----------|
| Translação | `W` `A` `S` `D` | Move o objeto selecionado |
| Rotação | `Q` `E` | Rotaciona em torno do centro |
| Escala | `+` `-` | Aumenta/diminui o tamanho |
| Cisalhamento | `H` `J` | Cisalhamento horizontal |

### 🎛️ Controles de Viewport
| Ação | Controle |
|------|----------|
| Pan | Arrastar com botão direito |
| Zoom | Scroll do mouse |
| Fit | Botão "Ajustar Vista" |
| Reset | Botão "Reset Vista" |

### 🎨 Visualização
- Grid opcional
- Exibição de vértices
- Anti-aliasing (Xiaolin Wu)
- Clipping automático nas bordas

---

## 🚀 Instalação

### Pré-requisitos

- Python 3.8 ou superior
- pip (gerenciador de pacotes)

### Passos

1. **Clone o repositório**
```bash
git clone https://github.com/Gustavofigura01/Sistema-Grafico-2D.git
cd Sistema-Grafico-2D
```

2. **Instale as dependências**
```bash
pip install -r requirements.txt
```

3. **Execute o sistema**
```bash
cd src
python main.py
```

---

## 🎮 Como Usar

### Carregando Objetos

1. Clique em **"Abrir OBJ"** ou pressione `Ctrl+O`
2. Selecione um arquivo `.obj` da pasta `examples/`
3. Os objetos serão listados no painel lateral

### Transformando Objetos

1. Selecione um objeto na lista
2. Use as teclas de atalho ou os botões do painel
3. As transformações são aplicadas em tempo real

### Navegando na Cena

- **Zoom**: Role o scroll do mouse
- **Pan**: Arraste com o botão direito
- **Fit**: Clique em "Ajustar Vista" para enquadrar todos os objetos

---

## 🏗️ Arquitetura

```
Sistema-Grafico-2D/
├── src/
│   ├── main.py          # Interface gráfica (Tkinter)
│   ├── half_edge.py     # Estrutura de dados Half-Edge
│   ├── obj_parser.py    # Parser Wavefront OBJ
│   ├── transform.py     # Transformações 2D (matrizes 3x3)
│   ├── viewport.py      # Sistema de viewport
│   └── clipping.py      # Cohen-Sutherland + Xiaolin Wu
├── examples/            # Arquivos OBJ de exemplo
├── docs/                # Documentação adicional
├── requirements.txt
├── LICENSE
└── README.md
```

### Módulos

| Módulo | Responsabilidade |
|--------|------------------|
| `half_edge.py` | Estrutura Half-Edge para malhas 2D |
| `obj_parser.py` | Leitura/escrita de arquivos OBJ |
| `transform.py` | Matrizes de transformação homogêneas |
| `viewport.py` | Conversão de coordenadas mundo/tela |
| `clipping.py` | Algoritmos de clipping e rasterização |
| `main.py` | Interface gráfica e integração |

---

## 📁 Exemplos

A pasta `examples/` contém diversos arquivos OBJ para teste:

| Arquivo | Descrição |
|---------|-----------|
| `formas_basicas.obj` | Quadrado, triângulo, pentágono, hexágono |
| `casa.obj` | Casa com telhado, janelas e árvore |
| `carro.obj` | Carro 2D com rodas e janelas |
| `foguete.obj` | Foguete espacial com planeta |
| `estrelas.obj` | Estrelas de 5 e 6 pontas |
| `utfpr.obj` | Letras "UTFPR" |
| `boneco.obj` | Personagem com chapéu |
| `cenario.obj` | Paisagem com montanhas e lago |
| `wireframes.obj` | Objetos usando linhas (comando `l`) |
| `setas_simbolos.obj` | Setas e símbolos diversos |

---

## 🧪 Algoritmos Implementados

### Cohen-Sutherland (Clipping de Linhas)
Algoritmo eficiente para recorte de linhas contra uma janela retangular usando códigos de região.

### Xiaolin Wu (Anti-Aliasing)
Algoritmo de rasterização de linhas com anti-aliasing baseado em intensidade de pixels.

### Sutherland-Hodgman (Clipping de Polígonos)
Algoritmo para recorte de polígonos convexos contra janela retangular.

### Estrutura Half-Edge
Representação de malhas poligonais que permite:
- Navegação eficiente entre vértices, arestas e faces
- Consultas topológicas em O(1)
- Manipulação de malhas não-manifold

---

## 📸 Screenshots

<div align="center">
<i>Interface do sistema com tema escuro e objetos carregados</i>
</div>

---

## 🛠️ Tecnologias

- **Python 3.8+** - Linguagem principal
- **Tkinter** - Interface gráfica
- **NumPy** - Operações matriciais
- **Estrutura Half-Edge** - Representação de malhas

---

## 👨‍💻 Autor

**Gustavo Figura**

- 🎓 Engenharia de Computação - UTFPR Toledo
- 📧 GitHub: [@Gustavofigura01](https://github.com/Gustavofigura01)

---

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---

## 🙏 Agradecimentos

- UTFPR - Campus Toledo
- Disciplina de Computação Gráfica
- Professor(a) responsável pela disciplina

---

<div align="center">

**⭐ Se este projeto foi útil, considere dar uma estrela!**

</div>
