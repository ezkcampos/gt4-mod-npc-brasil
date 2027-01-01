<div align="center">

# NPC Brasil no Gran Turismo 4

**Carros comuns das ruas brasileiras para o GT4 Revisited. O primeiro é o Fiat Uno CS Top 1.5 "CDR"**

![Versão](https://img.shields.io/badge/vers%C3%A3o-0.1.0-2ea44f) ![Jogo](https://img.shields.io/badge/jogo-GT4%20Revisited-1f6feb) [![Licença](https://img.shields.io/badge/licen%C3%A7a-CC%20BY--NC%204.0-f0b400)](LICENSE) [![YouTube](https://img.shields.io/badge/YouTube-Paddock%20Secreto-ff0000?logo=youtube&logoColor=white)](https://www.youtube.com/@paddock_secreto)

### [⬇ Baixar o uno_cdr.zip](https://github.com/ezkcampos/gt4-mod-npc-brasil/raw/main/download/uno_cdr.zip)

<img src="imagens/capa.jpg" width="100%">

</div>

O Uno veio do [NPC Brasil para Assetto Corsa](https://github.com/ezkcampos/assetto-corsa-mod-npc-brasil): prata queimado de sol, frente baixa sem grade, lanternas de cristal, rodas do Tempra e cintos vermelhos. A placa de Yoki, a ferrugem e os adesivos também vieram.

> [!IMPORTANT]
> Este mod é para o [**GT4 Revisited**](https://github.com/matt-pulsipher/GT4-revisited), a versão do GT4 para PC e celular. Ele **não** funciona no PS2 nem no PCSX2.

> [!NOTE]
> Versão **0.1.0**. Os arquivos foram validados com o código do próprio GT4 Revisited, mas o carro ainda não foi testado em corrida. Achou algo estranho? Abra uma [issue](../../issues) com uma captura de tela.

## Fiat Uno CS Top 1.5 "CDR"

| | |
|---|---|
| **Ano** | 1989 |
| **Motor** | 1.5 aspirado, 1.498 cm³ |
| **Potência** | 90 cv a 5.500 rpm |
| **Torque** | 125 Nm a 4.500 rpm |
| **Peso** | 850 kg, 62,5% na frente |
| **Tração e câmbio** | Dianteira, 5 marchas |
| **Pneus** | 185/55 R14 |
| **Preço no jogo** | Cr. 4.500, na concessionária Fiat |

<img src="imagens/traseira.jpg" width="49%"> <img src="imagens/lateral.jpg" width="49%">

<sub>Imagens renderizadas no Blender com os modelos do mod. Não são capturas do jogo.</sub>

## O que você precisa

- [GT4 Revisited](https://github.com/matt-pulsipher/GT4-revisited/releases) instalado
- A imagem do **seu** disco de Gran Turismo 4, que o GT4 Revisited já pede para funcionar

O GT4 Prologue não aceita carros de mod.

## Como instalar

1. Baixe o [`uno_cdr.zip`](https://github.com/ezkcampos/gt4-mod-npc-brasil/raw/main/download/uno_cdr.zip). Não precisa extrair.
2. No jogo, abra **Settings → Mods → Install mod** e escolha o ZIP. Também dá para arrastar o arquivo para a tela do menu.
3. Ligue o mod **NPC Brasil: Uno CDR**.
4. Procure o **Uno CS Top 1.5 CDR** na **Fiat**: na concessionária do Gran Turismo mode ou no Arcade.

<details>
<summary><b>Instalar copiando a pasta</b></summary>

Extraia o ZIP e copie a pasta `uno_cdr` para dentro de `mods` na pasta de dados do jogo:

| Sistema | Pasta |
|---|---|
| Windows | `%APPDATA%\GT4Revisited\GT4Revisited\mods` |
| Linux | `~/.local/share/GT4Revisited/GT4Revisited/mods` |
| Versão portátil | `mods`, ao lado do programa |

O `mod.ini` precisa ficar em `mods/uno_cdr/mod.ini`.

</details>

## Problemas comuns

| O que aconteceu | O que fazer |
|---|---|
| O carro não aparece | Abra **Settings → Mods** e veja se o mod está ligado para o seu disco. A página dele mostra o motivo quando um carro não entra |
| Aparece o aviso de doador ausente | Seu disco não tem o Panda Super i.e. '90. Abra uma issue dizendo a região do disco |
| O carro sumiu da garagem | O mod foi desligado. O save guarda o carro, e ele volta quando você liga o mod |
| O jogo ficou pesado | Em **Settings → Display**, reduza o **Car detail in races** |

## O que é do Uno e o que é emprestado

Todo carro de mod no GT4 Revisited parte de um carro do disco. O doador é o **Fiat Panda Super i.e. '90**.

| Do Uno | Do Panda |
|---|---|
| Carroceria, cabine, rodas, luzes e imagens de menu | Som do motor |
| Curva de torque, marchas, peso, medidas e pneus | Geometria de suspensão, ajustada para o peso do Uno |
| Aerodinâmica | Piloto, câmeras e peças da loja de tuning |

Os números vêm do [mod do Assetto Corsa](https://github.com/ezkcampos/assetto-corsa-mod-npc-brasil). A única mudança foi no fim da curva de torque, ajustada para o pico dar 90 cv em vez de 93.

## Para quem quer mexer

```text
uno_cdr/                o mod, como ele vai para o ZIP
├── mod.ini             nome, versão e autor
├── cars/               ficha do carro: motor, câmbio, medidas, luzes e preço
├── wheels/             a roda do Tempra
├── models/             .glb de menu, corrida, noite e rodas
└── images/             foto, miniatura e logotipo dos menus
download/               o uno_cdr.zip pronto para instalar
ferramentas/            o conversor de KN5 para .glb e o empacotador
```

Para mudar potência, marchas ou preço, edite `cars/uno_cdr_89.ini` em qualquer editor de texto. As chaves estão no [manual do GT4 Revisited](https://github.com/matt-pulsipher/GT4-revisited/blob/main/docs/PLAYING.md#mod-cars).

| Modelo | Triângulos |
|---|---:|
| Menu e garagem | 92 mil |
| Corrida, de perto | 49 mil |
| Corrida, a média distância | 17 mil |
| Corrida, longe e no retrovisor | 4 mil |

Para gerar os modelos de novo a partir do carro do Assetto Corsa:

```sh
pip install numpy pillow texture2ddecoder meshoptimizer
python3 ferramentas/uno_gt4.py caminho/para/ez_uno_cdr_89 uno_cdr
sh ferramentas/empacotar.sh
```

## Créditos

- **Carro e mod:** Ezequiel, do canal [Paddock Secreto](https://www.youtube.com/@paddock_secreto)
- **Homenagem:** canal [Carro de Review](https://www.youtube.com/@carrodereview), dono do Uno que inspirou este. Homenagem de fã, sem vínculo oficial.
- **GT4 Revisited:** [matt-pulsipher](https://github.com/matt-pulsipher/GT4-revisited)
- **Referência de conversão:** [GT Mod Manager](https://github.com/sxdot/GT-Mod-Manager)

Vai usar em vídeo? Copie e cole na descrição:

```text
Uno CDR para GT4, por Paddock Secreto
Canal: https://www.youtube.com/@paddock_secreto
Download: https://github.com/ezkcampos/gt4-mod-npc-brasil
```

## Licença

[CC BY-NC 4.0](LICENSE), a mesma do NPC Brasil. Pode usar, modificar e compartilhar com crédito. Não pode vender. Vídeos e lives monetizados estão liberados com o crédito.

A licença não inclui as marcas, os logotipos nem os adesivos do canal Carro de Review, que pertencem aos seus donos. Este repositório não contém nenhum arquivo do disco de Gran Turismo 4.

<div align="center"><sub>Projeto de fã, gratuito e sem ligação com a Fiat, a Polyphony Digital ou a Sony.</sub></div>
