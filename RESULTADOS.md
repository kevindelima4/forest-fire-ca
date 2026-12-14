# Resumo dos resultados (para escrever o artigo)

Números gerados por `python run_all.py` em 14/12/2026. Todos vêm dos arquivos em
`results/`. Parâmetro comum: p = 0,05 (crescimento); f/p é a razão entre raio e crescimento.

## Velocidade (results/benchmark.csv)

| grade | laço (s por passo) | vetorizado (s por passo) | ganho |
|---|---|---|---|
| 100 x 100 | 0,011 | 0,0002 | 56 vezes |
| 200 x 200 | 0,032 | 0,0003 | 127 vezes |
| 400 x 400 | 0,123 | 0,0010 | 124 vezes |

O teste `test_vetorizado_igual_ao_laco` mostra que, com os mesmos números aleatórios, a
versão nova dá exatamente a mesma grade que a antiga em 40 passos seguidos.

## E1. Equilíbrio (Fig. 2, results/e1_resumo.csv)

Grade 256 x 256, 5 sementes, 3.000 passos, média depois do passo 500.

| f/p | passo a passo | queima instantânea |
|---|---|---|
| 1/10 | 0,333 | 0,306 |
| 1/100 | 0,403 | 0,361 |
| 1/1000 | 0,428 | 0,382 |
| 1/10000 | 0,432 | 0,415 |

- De qualquer ponto de partida (60% de árvores), a floresta chega a um equilíbrio em
  menos de 500 passos, e as 5 sementes concordam até a terceira casa decimal (desvio
  entre sementes de no máximo 0,004).
- Quanto mais raro o raio (f/p menor), mais densa fica a floresta.
- Na queima instantânea com f/p = 1/10000 a densidade oscila muito (desvio de 0,19 ao
  longo do tempo), porque um incêndio sozinho chega a queimar boa parte da grade de 256 x
  256. É efeito do tamanho finito da grade.

## E2. Tamanho dos incêndios (Fig. 3, results/e2_expoentes.csv)

Grade 512 x 512, queima instantânea, 15.000 passos registrados.

| f/p | incêndios | densidade | maior incêndio | expoente τ |
|---|---|---|---|---|
| 1/250 | 303.824 | 0,372 | 19.119 | 1,09 ± 0,01 |
| 1/1000 | 78.154 | 0,382 | 62.562 | 1,16 ± 0,01 |
| 1/4000 | 19.677 | 0,388 | 151.752 | 1,21 ± 0,01 |

- A frequência dos incêndios cai como uma lei de potência, P(s) ~ s^(-τ), por cerca de
  três ordens de grandeza: muitos incêndios pequenos e poucos enormes.
- τ foi ajustado entre 10 e 1.000 árvores. Ele sobe um pouco quando f/p diminui, o que é
  comum nesse modelo (o expoente medido depende do tamanho da faixa em lei de potência).
- O ponto onde a curva despenca (o maior incêndio típico) cresce quando f/p diminui:
  raios mais raros deixam acumular mais combustível.
- Conferir antes de citar: a literatura do modelo relata expoentes da distribuição de
  incêndios perto de 1,1 a 1,2 e densidade crítica perto de 0,41 (Clar, Drossel e
  Schwabl, 1996). Os nossos valores ficam nessa faixa; a densidade fica um pouco abaixo
  porque usamos p = 0,05, longe do limite p → 0 da teoria.

## E3. Geometria da área queimada (Fig. 4, results/e3_dimensoes.csv)

Grade 512 x 512, f/p = 1/1000, os 10 maiores incêndios de cada rodada, caixas de 2 a 64.

| vizinhança | densidade | dimensão D (média ± desvio, 10 incêndios) |
|---|---|---|
| von Neumann | 0,382 | 1,78 ± 0,02 |
| Moore | 0,249 | 1,83 ± 0,02 |

- A área queimada é fractal: 1 < D < 2. Não é uma mancha cheia nem uma linha.
- Com Moore (8 vizinhos) o fogo passa também pela diagonal. A floresta de equilíbrio fica
  muito mais rala (0,25 contra 0,38), mas as cicatrizes ficam um pouco mais compactas.

## E4. Supressão de focos (Fig. 5, results/e4_supressao.csv)

Grade 256 x 256, f/p = 1/1000, 3 sementes, 8.000 passos. "Grande" = mais de 5% da grade.

| q | política | densidade | incêndios por 1.000 passos | grandes por 1.000 passos | média do 1% maior | área queimada por passo |
|---|---|---|---|---|---|---|
| 0 | qualquer foco | 0,383 | 1.293 | 179 | 22.502 | 2.023 |
| 0,5 | qualquer foco | 0,387 | 656 | 127 | 34.270 | 2.009 |
| 0,9 | qualquer foco | 0,417 | 141 | 50 | 54.782 | 1.911 |
| 0 | só até 100 árvores | 0,383 | 1.296 | 177 | 22.941 | 2.022 |
| 0,5 | só até 100 árvores | 0,383 | 906 | 179 | 24.105 | 2.023 |
| 0,9 | só até 100 árvores | 0,382 | 596 | 178 | 25.051 | 2.025 |

(Todos os valores de q estão no CSV.)

- **Apagar qualquer foco:** com q = 0,9 há 9 vezes menos incêndios, mas o 1% maior fica
  2,4 vezes maior (de 22,5 mil para 54,8 mil árvores) e a floresta fica mais densa. A área
  queimada por passo quase não muda: o que cresce acaba queimando, só que de uma vez.
- No modo de queima instantânea, apagar um raio é o mesmo que ele não ter caído, então
  essa política equivale a trocar f por f(1 − q). Os números confirmam: com q = 0,9 a
  densidade (0,417) bate com a do E1 para f/p = 1/10000 (0,415).
- **Apagar só focos pequenos:** some metade dos incêndios, mas o número de incêndios
  grandes não muda e o 1% maior cresce cerca de 9%. A área queimada é a mesma: os
  incêndios pequenos apagados queimavam pouca área.
- Resposta à pergunta do título: no modelo, apagar focos **não reduz a área queimada** no
  longo prazo. Apagar todos os focos troca muitos incêndios pequenos por poucos incêndios
  muito maiores; apagar só os pequenos quase não muda os grandes.

## Limites (para a Discussão)

Sem vento, relevo, umidade, tipos de vegetação ou tempo de queima. A grade de 512 x 512
ainda limita o tamanho dos maiores incêndios quando f/p é muito pequeno.
