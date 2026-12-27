# Diagramação NPE (nome provisório)

PRD • Rascunho para revisão • 27/12/2026
Autor: Editora NPE

> Cada item está marcado como **[Decidido]** (respondido pela NPE), **[Proposto]** (a aprovar) ou **[A validar]** (depende de teste ou informação).

## 1. Visão geral

Ferramenta web que recebe um manuscrito em Word e devolve o livro diagramado: PDF/X-1a para gráfica, PDF para o KDP e EPUB para o digital. A equipe NPE revisa e aprova antes da liberação dos arquivos finais.

Começa como ferramenta interna. Depois de validada em livros reais, é vendida ao público, por livro. **[Decidido]**

## 2. Público e contexto

- **Fase 1:** equipe da Editora NPE. **[Decidido]**
- **Fase 2:** público geral, principalmente autores com manuscrito pronto. **[Decidido]**
- **Tipo de livro:** não ficção com tabelas, quadros e exercícios. **[Decidido]**

## 3. Problema e frequência

O fechamento da diagramação é a etapa que mais gera retrabalho. Hoje o miolo é feito no Word e fechado em PDF/X-1a no Acrobat Pro.

- Volume: 3 a 4 livros por mês.
- Prazo médio: 90 dias para o projeto inteiro, não só a diagramação. **[Decidido]**
- **[A validar]**: quantos dias e horas desse prazo são da diagramação e do fechamento. É só essa parte que a ferramenta reduz.
- **[A validar]**: o que exatamente volta no fechamento (cor, imagem, quebra de página, fonte, margem, correções do autor).

## 4. Alternativas atuais

| Alternativa | Limite para a NPE |
|---|---|
| Word + Acrobat Pro (processo atual) | Manual; o erro aparece no fim |
| Livro Pronto (R$ 197) | Só digital, segundo a página de vendas |
| Curso Diagramação Express (R$ 167) | Ensina a fazer no Word; não automatiza |
| TypeReady (a partir de US$ 19 por livro) | Faz gráfica e KDP; é o concorrente mais próximo. **[A validar]**: testar com um livro com tabelas |

## 5. Objetivos e resultados

Objetivo principal: vender a ferramenta. **[Decidido]** A fase interna existe para provar que ela funciona.

Critérios para passar da fase 1 para a fase 2 **[Proposto]**:

1. Cinco livros reais da NPE fechados pela ferramenta.
2. Nenhum arquivo recusado pela gráfica ou pelo KDP nesses cinco livros.
3. Tempo de diagramação e número de voltas menores que os de hoje. É preciso medir os valores atuais antes de começar.

## 6. Requisitos funcionais

### RF01 — Importar o Word

Lê `.docx` com títulos, parágrafos, itálico, negrito, listas, notas de rodapé, tabelas e imagens.

Aceitação: nenhum texto do original se perde. O sistema compara a contagem de palavras da entrada com a da saída e mostra a diferença.

### RF02 — Confirmar a estrutura

Mostra os capítulos e blocos detectados para a equipe corrigir: parte, capítulo, subtítulo, quadro, exercício, citação, tabela.

Aceitação: a equipe muda o tipo de um bloco sem voltar ao Word.

### RF03 — Blocos de não ficção

Estilos próprios para tabela, quadro de destaque, exercício com linhas para resposta, lista de verificação e citação.

Aceitação: tabela longa continua na página seguinte com o cabeçalho repetido; quadro curto não se divide entre páginas.

### RF04 — Modelos visuais NPE

Quatro modelos na primeira versão, nos formatos 14×21 e 16×23 cm, cada um em versão colorida e em preto. **[Proposto]**

Aceitação: trocar o modelo não altera o conteúdo nem os tipos de bloco.

### RF05 — Cor do miolo

A escolha é feita por livro. **[Decidido]**

- **Colorido:** tudo em CMYK, inclusive imagens.
- **Preto e branco:** tudo em escala de cinza, inclusive imagens.

Aceitação: o arquivo final não contém RGB. O texto preto usa só a tinta preta nas duas versões.

### RF06 — PDF/X-1a para gráfica

Fontes incorporadas, sem transparência, com sangria e área de corte definidas. **[Decidido]**

Aceitação: aprovado no Preflight PDF/X-1a do Acrobat Pro e aceito pela gráfica.

### RF07 — PDF para o KDP

Margem interna calculada pelo número de páginas. **[Decidido]** quanto ao canal.

Aceitação: sem erros no pré-visualizador de livro impresso do KDP.

### RF08 — EPUB

Sumário navegável, imagens e tabelas legíveis em leitor digital.

Aceitação: sem erros no EPUBCheck e conferido no Kindle Previewer.

### RF09 — Conferência antes do fechamento

Aponta, com o número da página: imagem com baixa resolução, texto fora da margem, linha isolada no topo ou no pé da página, tabela cortada e capítulo vazio.

Aceitação: problema grave bloqueia a aprovação; aviso leve pode ser aceito com justificativa.

### RF10 — Aprovação da equipe

Estados: rascunho, em revisão, ajustes pedidos, aprovado. A aprovação final é sempre da equipe NPE. **[Decidido]**

Aceitação: os arquivos finais só são liberados após a aprovação. Qualquer mudança posterior cria nova versão e exige nova aprovação.

## 7. Permissões

- **Administrador:** tudo, inclusive modelos e usuários.
- **Equipe NPE:** cria, edita, revisa e aprova.
- **Autor (fase 2):** vê e edita só os próprios livros; não aprova.

## 8. Integrações e dependências

- Fase 1: nenhuma integração externa obrigatória.
- Fase 2: pagamento por livro. **[A validar]**: meio de pagamento.
- Requisitos técnicos da gráfica, com o perfil de cor exigido. **[A validar]**

## 9. Restrições e requisitos de qualidade

### Teste técnico feito em 27/12/2026

Um miolo de três páginas com tabela, quadro colorido, foto e sangria foi gerado com Chromium e convertido com Ghostscript, sem o Acrobat.

| Verificação | Colorido | Preto e branco |
|---|---|---|
| Imagens | CMYK | Escala de cinza |
| RGB restante nas páginas | Nenhum | Nenhum |
| Texto preto só na tinta preta | Sim | Sim |
| Fontes incorporadas | Sim | Sim |
| Transparência | Nenhuma encontrada | Nenhuma encontrada |

Achado importante: a conversão direta transformava o texto preto em mistura de quatro tintas, o que pode borrar letra pequena na impressão. O teste corrigiu isso separando os tons neutros antes da conversão.

Limites do teste:

- Os arquivos **não passaram por um Preflight PDF/X-1a**. A identificação X-1a foi gravada pelo teste e não comprova conformidade.
- O perfil de cor é genérico; falta o da gráfica.
- A página saiu com diferença de cerca de 0,1 mm na altura; é preciso corrigir.

### Arquitetura **[Proposto]**

- Projeto separado do Banco de Ideias, com repositório próprio.
- Interface e dados no mesmo padrão já usado pela NPE: Cloudflare Workers e D1, com arquivos no R2.
- A geração do PDF precisa de um servidor com Chromium e Ghostscript, que não rodam em um Worker comum. Opção a avaliar: Cloudflare Containers.
- Licenças: Ghostscript e Vivliostyle usam AGPL. Avaliar as obrigações ou a licença comercial **antes da venda ao público**.
- Manuscritos são privados, com acesso validado no servidor e prazo de exclusão definido.

## 10. Escopo inicial e fora de escopo

Dentro: RF01 a RF10, para uso da equipe.

Fora da primeira versão: capa e lombada, ficha catalográfica, ISBN, escrita ou revisão por IA, livro infantil ilustrado, edição pelo celular, pagamento e cadastro público.

## 11. Jornada e UX

1. Criar o livro: título, formato, colorido ou preto e branco.
2. Enviar o Word.
3. Confirmar a estrutura.
4. Escolher o modelo e ver as páginas.
5. Corrigir os avisos da conferência.
6. Enviar para revisão e aprovar.
7. Baixar os três arquivos.

## 12. Referências e concorrentes

- Livro Pronto e Diagramação Express: https://descomplicandoseulivro.shop/dexpress/ (página lida em 26/12/2026; aplicativo não testado)
- TypeReady: https://typeready.app/pt (dados de resultado de busca)
- Built&Written: https://www.builtwritten.com/pt/ai-book-formatter (dados de resultado de busca)
- Vivliostyle, guia de CMYK: https://docs.vivliostyle.org/en/cookbook/cmyk/ (dados de resultado de busca)

Textos, modelos e identidade visual serão próprios da NPE.

## 13. Oportunidade e canais

Venda por livro. **[Decidido]**

A revisão humana é o diferencial, mas tem custo por livro e limita quantos podem ser vendidos por mês. **[Proposto]**: preço único que já inclua uma rodada de revisão, definido depois de medir quantas horas a equipe gasta por livro na fase 1.

## 14. Hipóteses, riscos e dúvidas

| Risco | Como reduzir |
|---|---|
| Gráfica recusar o PDF | Enviar arquivo de teste antes de construir as telas |
| Word fora de padrão, com títulos feitos à mão | Etapa de confirmação da estrutura (RF02) e testes com manuscritos reais |
| Tabelas complexas quebrarem mal | Usar o livro mais difícil da NPE como referência |
| Revisão humana virar gargalo na venda | Medir as horas por livro na fase 1 |

## 15. Etapas sugeridas

1. Comparar o Word e o PDF/X-1a de um livro já publicado.
2. Refazer um capítulo desse livro e validar no Acrobat, na gráfica e no KDP.
3. Só então construir importação, estrutura e modelos.
4. Adicionar conferência e aprovação.
5. Fechar cinco livros reais e medir.
6. Decidir preço e abrir ao público.
