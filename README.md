# Rubik's Cube Solver

App web em Python que resolve o cubo mágico 3×3: você pinta as cores do seu cubo na tela e ele mostra a solução passo a passo, em cerca de 20 movimentos.

![Tela do app](tela.png)

## Como rodar

Precisa do Python 3.10 ou mais novo.

```bash
pip install -r requirements.txt
python app.py
```

Depois abra http://localhost:5000 no navegador. Para ver funcionando sem pintar nada, clique em **Load Example** e em **Solve Cube**.

## Como pintar o seu cubo

Segure o cubo com o centro **branco em cima** e o **verde virado para você**. O vermelho fica à direita. Copie cada face olhando de frente para ela:

| Face | O que fica em cima enquanto você olha |
|---|---|
| Verde, vermelha, azul e laranja | branco |
| Branca | azul |
| Amarela | verde |

Para resolver, volte à posição inicial e siga os passos sem girar o cubo inteiro.

## Os movimentos

Cada letra é uma face: `U` cima, `D` baixo, `F` frente, `B` trás, `R` direita, `L` esquerda.

- `R`: gira no sentido horário, olhando de frente para a face
- `R'`: gira no sentido anti-horário
- `R2`: gira meia volta

## Como funciona

- A solução vem do algoritmo de duas fases de Herbert Kociemba, pela biblioteca [kociemba](https://github.com/muodov/kociemba).
- Antes de resolver, o app confere se o cubo existe de verdade. Se algum adesivo foi pintado errado e o cubo ficou impossível, ele avisa.
- A tela é um único arquivo HTML com JavaScript puro, servido pelo Flask.

## Testes

```bash
pip install pytest
python -m pytest
```

## Licença

[MIT](LICENSE)
