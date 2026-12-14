# Prompts de IA usados

A disciplina pede o texto dos prompts de IA usados no trabalho. O código desta versão 2
foi escrito com a ajuda do assistente Claude, da Anthropic, dentro do app Claude Duet.

## 1. Mensagens do aluno

As mensagens que o aluno escreveu ao assistente, na ordem:

1. Escolha do tema, quando o assistente apresentou três opções (incêndio florestal,
   gripe no espaço, trânsito na BR-232):

   > Incêndio florestal

2. Pedido para seguir para o código, depois do plano pronto:

   > Prossiga

## 2. Especificação seguida pelo assistente

O assistente trabalhou a partir do plano do artigo, montado com o aluno antes do código.
A parte do plano que descreve o código (seção "Plano do código") pedia:

> Trocar o laço duplo por operações vetorizadas do NumPy (np.roll para os vizinhos), o
> que permite grades de 256 por 256 ou maiores. Bordas periódicas (toroide) como padrão,
> com opção de bordas fixas. Vizinhança configurável: von Neumann (4) ou Moore (8). Modo
> de queima instantânea: quando cai um raio, todo o aglomerado conectado queima no mesmo
> passo (scipy.ndimage.label). Parâmetro novo q: probabilidade de um foco ser apagado
> antes de se espalhar. Semente aleatória fixa e salvamento dos resultados em CSV.
>
> E1: f/p em 4 valores, 5 sementes, 3.000 passos (descartar os 500 primeiros).
> E2: f/p pequeno, muitos raios registrados; histograma log-log e ajuste do expoente.
> E3: pegar os maiores incêndios, box-counting com caixas de 1 a 128; repetir com Moore.
> E4: q em 0; 0,25; 0,5; 0,75; 0,9. Densidade média, número de incêndios e tamanho do 1% maior.

## 3. Decisões tomadas pelo assistente

- A versão em laço (`src/legado.py`) foi reconstruída a partir da descrição do artigo de
  fevereiro, para medir o ganho de velocidade e testar que o resultado é idêntico.
- No E4 foram rodadas duas políticas: apagar qualquer foco e apagar só focos de até 100
  árvores.

## 4. Prompt do artigo

O texto do artigo (`article/artigo.tex` e `article/artigo.pdf`) também foi redigido com a
ajuda do assistente, a partir dos números em `RESULTADOS.md` e `results/`, do esboço do
plano do artigo (seção "Esboço do artigo") e do artigo de fevereiro de 2026. A mensagem
do aluno, depois de o assistente listar o que faltava para a entrega final, foi:

> Escreve o artigo

O assistente seguiu as regras da entrega dadas pelo professor: formato científico no
modelo Scientific Reports ou Science, de 2 a 6 páginas, explicando por que o código é
relevante e para que serve, com o link do GitHub no texto. As referências foram
conferidas em fontes públicas, e cada número do texto foi conferido com os arquivos de
`results/`.

<!-- Acrescente aqui qualquer outro prompt que você usar ao revisar o artigo. -->
