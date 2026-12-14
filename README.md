# Incêndio florestal em autômato celular, versão 2

Código do artigo final de **Fundamentos de Autômatos Celulares (BSI-UFRPE, 2026.2)**.

Kevin Vinícius Ferreira de Lima · Docente: Prof. Jones Albuquerque

O projeto retoma o modelo de Drossel e Schwabl (1992) do trabalho de fevereiro de 2026 e
pergunta: **apagar focos de incêndio diminui os grandes incêndios?** Em relação à versão
antiga, o código agora:

- calcula a grade inteira de uma vez com NumPy, sem laço célula por célula (de 55 a 125
  vezes mais rápido, conforme o tamanho da grade; ver `results/benchmark.csv`), e o teste `tests/test_modelo.py`
  confere que o resultado é idêntico ao da versão em laço;
- tem bordas periódicas (toroide) ou fixas e vizinhança de von Neumann ou de Moore;
- tem um modo de **queima instantânea**, em que o aglomerado inteiro atingido por um raio
  queima no mesmo passo, o que dá a cada incêndio um tamanho bem definido;
- tem um parâmetro de **supressão** `q`, a chance de apagar um foco antes de ele se
  espalhar, com a opção de só conseguir apagar focos pequenos;
- usa sementes aleatórias fixas: rodar de novo dá os mesmos números e as mesmas figuras.

## Como rodar

```bash
pip install -r requirements.txt
python run_all.py
```

`run_all.py` roda os testes, a medição de velocidade, os quatro experimentos e gera as
cinco figuras em `figures/` e as tabelas em `results/` (cerca de 7 minutos em 4 núcleos).
Cada script em `experiments/` também roda sozinho, por exemplo
`python experiments/e2_tamanhos.py`.

## Estrutura

```
src/model.py          estados, regras, passo vetorizado e passo de queima instantânea
src/clusters.py       rotulagem de aglomerados com bordas periódicas
src/fractal.py        dimensão por contagem de caixas (box-counting)
src/legado.py         versão em laço, só para comparação e teste
experiments/
  benchmark.py        laço x vetorizado
  fig1_instantaneos.py  Fig. 1
  e1_equilibrio.py    E1 / Fig. 2: densidade de equilíbrio para várias razões f/p
  e2_tamanhos.py      E2 / Fig. 3: distribuição dos tamanhos dos incêndios
  e3_fractal.py       E3 / Fig. 4: dimensão fractal da área queimada
  e4_supressao.py     E4 / Fig. 5: política de supressão de focos
tests/test_modelo.py  testes de conferência
results/              CSVs e dados gerados
figures/              PNGs (300 dpi) das figuras do artigo
PROMPTS.md            prompts de IA usados (exigência da disciplina)
RESULTADOS.md         resumo dos números para escrever o artigo
```

## O modelo

Estados: 0 = vazia, 1 = árvore, 2 = em chamas.

**Passo a passo** (`proximo_passo`), as quatro regras do modelo original, aplicadas a
todas as células ao mesmo tempo:

1. célula em chamas vira vazia;
2. árvore com algum vizinho em chamas pega fogo;
3. célula vazia vira árvore com probabilidade `p`;
4. árvore sem vizinho em chamas pega fogo com probabilidade `f` (raio); com supressão,
   o raio é apagado com probabilidade `q`.

**Queima instantânea** (`passo_instantaneo`): árvores crescem com probabilidade `p`,
raios caem com probabilidade `f` em cada árvore e cada aglomerado atingido queima
inteiro. É o limite de separação de escalas usado na literatura para medir o tamanho
dos incêndios.

## Referências

- Drossel, B. & Schwabl, F. (1992). Self-organized critical forest-fire model. *Phys. Rev. Lett.* 69, 1629.
- Bak, P., Tang, C. & Wiesenfeld, K. (1987). Self-organized criticality. *Phys. Rev. Lett.* 59, 381.
- Clar, S., Drossel, B. & Schwabl, F. (1996). Forest fires and other examples of self-organized criticality. *J. Phys.: Condens. Matter* 8, 6803.
- Malamud, B. D., Morein, G. & Turcotte, D. L. (1998). Forest fires: an example of self-organized critical behavior. *Science* 281, 1840.
