# Protótipo de diagramação da Editora NPE

Gera um miolo 16×23 cm a partir de um conteúdo estruturado, em quatro modelos. É um protótipo: não faz parte do aplicativo Banco de Ideias nem do deploy dele.

| Modelo | Uso sugerido |
|---|---|
| `essencial` | Negócios, carreira e gestão |
| `impacto` | Vendas, liderança e palestrantes |
| `classico` | Biografia, direito e ensaio |
| `pratico` | Métodos, cursos e livros com exercícios |

Todos usam o mesmo `amostra.html`; só o CSS em `modelos/` muda.

## Como gerar

Requer Node, Python 3, Ghostscript e Chromium.

```sh
npm install
pip install pikepdf lxml pyphen segno
python3 gerar.py --icc /caminho/perfil-cmyk.icc
```

Para mudar a cor de destaque do livro, acrescente `--cor "#0B6E4F"`. Os tons são derivados dela com contraste mínimo garantido; `python3 -m unittest teste_paleta` confere isso.

O perfil de cor não está no repositório. Use o indicado pela gráfica; a condição padrão é `FOGRA39`. Os PDFs saem em `saida/`, em cor e em preto e branco.

## Limites

- Os metadados PDF/X-1a são gravados pelo script. A conformidade só é confirmada por um Preflight.
- O conteúdo ainda é um HTML preparado à mão; a importação do Word não está aqui.
- Blocos que não podem ser divididos podem deixar espaço vazio no fim da página.
- As fontes usadas têm licença aberta (SIL OFL).
