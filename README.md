# 100.000 Partículas

Projeto pessoal meu, Vinícius: uma visualização 3D hiper-realista feita
com 100.000 partículas finas e densas. Na forma de cérebro, são 75.000
partículas no córtex, 9.000 no cerebelo, 3.000 no tronco encefálico e
13.000 no núcleo interno.

Os mesmos pontos se transformam em cinco formas, com profundidade 3D
real, sombreamento por distância e brilho cinematográfico:

- **Cortex** — cérebro de perfil com giros e sulcos detalhados, fissura
  longitudinal, lobo temporal, cerebelo listrado e tronco encefálico;
  cores suaves por região (violeta, ciano, verde-água, âmbar e rosa)
- **Andromeda** — galáxia espiral com núcleo dourado e braços coloridos
- **Genome** — dupla hélice de DNA verde e ciano com degraus rosas
- **Oracle** — esfera de rede neural em gradiente
- **Singularity** — buraco negro com disco de acreção laranja brilhante,
  anel de fótons e jatos azuis

## Como rodar

Abra `index.html` no navegador. Não precisa instalar nada nem de
internet: é um arquivo único, com WebGL e JavaScript puro.

Recursos:

- Troca automática de forma a cada poucos segundos, ou pelas abas
- **Grow** — a forma cresce a partir de um ponto
- **Split** — separa as partículas em grupos
- **Colors** — gira a paleta de cores
- Arrastar gira a cena com inércia; no celular, a pinça ajusta o zoom
- Layout responsivo pensado primeiro para o celular, sem textos
  sobrepostos e com as abas de formas na parte inferior

## Prévias em Python

```bash
pip install Pillow numpy
python3 preview.py
```

Gera três prévias com interface mínima (só um chip "100.000 partículas"
e as abas inferiores), usando a mesma matemática de giros, sulcos,
cores por região, glow e tonemap da versão WebGL:

- `ai_brain.png` — desktop, 1400×1000
- `ai_brain_mobile.png` — celular, 780×1688, cérebro centrado sem corte
- `ai_brain.gif` — cérebro girando, 700×500
