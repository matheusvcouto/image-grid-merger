# Image Grid Merger

Ferramenta CLI em Python para mesclar múltiplas imagens em grids configuráveis. Ideal para criar folhas de contato, álbuns ou organizar fotos.

## Funcionalidades

- **Grids Flexíveis**: Defina linhas x colunas (ex: `3x3`) ou quantidade alvo por página (ex: `10`).
- **Layout Inteligente**: Imagens "largas" (wide) ocupam automaticamente 2 espaços horizontais.
- **Formatos de Saída**: Suporte para formato Quadrado (padrão) ou A4 (vertical/horizontal, ideal para impressão). Saída em múltiplos PNG ou único PDF com múltiplas páginas.
- **Estilização**: Controle de espaçamento (padding) e cor de fundo (branco ou transparente).
- **Processamento em Lote**: Se houver muitas imagens, gera múltiplos arquivos de saída automaticamente.

## Instalação

Este projeto utiliza [uv](https://github.com/astral-sh/uv) para gerenciamento de dependências.

1. Instale o `uv` (se ainda não tiver):

   ```bash
   pip install uv
   ```

2. Instale as dependências do projeto:
   ```bash
   uv sync
   ```

## Como Usar

Coloque suas imagens (.jpg, .png, .webp) na pasta `input/` e execute o script. Os resultados serão salvos em `output/`.

### Uso Básico

Gera grids 3x3 quadrados com fundo branco.

```bash
uv run src/main.py
```

### Grids e Layouts

**Definir Grid Fixo (Linhas x Colunas)**

```bash
# Cria um grid com 4 linhas e 5 colunas
uv run src/main.py --grid "4x5"
```

**Definir Quantidade por Página (Automático)**
O script calcula o melhor layout para caber X imagens por página.

```bash
# Tenta colocar 10 imagens por página
uv run src/main.py --grid "10"
```

### Tamanho e Estilo

**Formato A4 (Para Impressão)**
Gera arquivos com dimensões de A4 a 300dpi (~2480x3508 px).

```bash
uv run src/main.py --size a4
```

**Adicionar Espaçamento (Padding)**
Adiciona margem branca entre as imagens (em pixels).

```bash
uv run src/main.py --padding 50
```

**Fundo Transparente**

```bash
uv run src/main.py --bg transparent
```

**Formato de Saída**
Gera múltiplos arquivos PNG (padrão) ou um único PDF com múltiplas páginas.

```bash
# Múltiplos PNG (padrão)
uv run src/main.py --format png

# Único PDF
uv run src/main.py --format pdf

# PDF A4 em pé (portrait, padrão)
uv run src/main.py --format pdf --size a4

# PDF A4 deitado (landscape)
uv run src/main.py --format pdf --size a4 --pdf-orientation landscape
```

### Exemplo Completo

Gerar páginas A4 com aproximadamente 10 fotos cada, fundo branco e espaçamento de 20px:

```bash
uv run src/main.py --grid 10 --size a4 --padding 20 --bg white
```

Gerar um PDF único com páginas quadradas e 5 imagens por página:

```bash
uv run src/main.py --grid 5 --size square --format pdf
```

Gerar um PDF A4 landscape com 8 imagens por página:

```bash
uv run src/main.py --grid 8 --size a4 --format pdf --pdf-orientation landscape
```

## Estrutura do Projeto

- `input/`: Pasta para suas imagens de origem.
- `output/`: Pasta onde os grids gerados serão salvos.
- `src/main.py`: Script principal.

## Exemple

```bash
uv run src/main.py --grid 10 --size a4 --padding 20 --bg white
```

```bash
uv run src/main.py --grid "4x4" --size a4 --padding 10 --bg transparent
```
