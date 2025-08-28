# Assistente Virtual em Python (PT-BR)

Sistema de assistência virtual utilizando **Processamento de Linguagem Natural (PLN)** com comandos de voz, baseado nas bibliotecas do curso. Inclui:

- **Speech-to-Text (STT):** reconhecimento de fala com `speech_recognition` (Google Web Speech API).
- **Text-to-Speech (TTS):** síntese de voz offline com `pyttsx3` (tenta voz pt-BR automaticamente).
- **Ações por voz:** abrir pesquisa na **Wikipedia**, abrir **YouTube**, mostrar **farmácia mais próxima** (Google Maps), dizer **as horas**, e **pesquisar no Google**.
- Código em **Python 3.9+**.

> Exemplos de referência do curso (citados no enunciado):
> - Text to speech: https://github.com/diegobrunoDIO/Text-to-Speech-DIO  
> - Speech to text: https://github.com/diegobrunoDIO/Speech-to-text-ML-DIO

---

## ⚙️ Requisitos

- Python 3.9 ou superior
- Microfone funcional
- Internet (para STT via Google e para abrir páginas)
- Pacotes Python (instale via `pip`):
  ```bash
  pip install -r requirements.txt
  ```

> **Windows (PyAudio):** se tiver erro ao instalar `pyaudio`, use:
> ```bash
> pip install pipwin
> pipwin install pyaudio
> ```
> Ou instale um wheel compatível com sua versão do Python/Windows.

> **Linux/macOS:** pode ser necessário instalar bibliotecas do sistema (portaudio):
> - **Ubuntu/Debian:** `sudo apt-get install portaudio19-dev python3-pyaudio`
> - **macOS (brew):** `brew install portaudio` e depois `pip install pyaudio`

---

## 📦 Estrutura do Projeto

```
assistente_virtual/
├─ main.py
├─ requirements.txt
└─ README.md
```

---

## 🚀 Como executar

1. Crie um ambiente virtual (opcional, recomendado):
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # Linux/macOS
   source .venv/bin/activate
   ```

2. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

3. Execute o assistente:
   ```bash
   python main.py
   ```

4. Fale um comando quando ouvir "Estou ouvindo. Diga 'sair' para encerrar."

---

## 🗣️ Exemplos de Comando

- **Wikipedia:** "Pesquisar na Wikipedia sobre Inteligência Artificial"
- **YouTube:** "Abrir o YouTube sobre música lo-fi"
- **Farmácia:** "Mostrar a farmácia mais próxima" / "farmácia perto de mim"
- **Horas:** "Que horas são?"
- **Google:** "Pesquisar no Google por vagas de estágio em dados"
- **Encerrar:** "Sair", "Parar", "Encerrar"

---

## 🧠 Como funciona (resumo técnico)

- **STT:** `speech_recognition` + microfone (`PyAudio`) para capturar áudio e enviar para **Google Web Speech** (idioma `pt-BR`).
- **NLU simples:** conjunto de **regex** e **heurísticas** para identificar intenções (Wikipedia, YouTube, Farmácia, Horas, Google).
- **Ações:** usa `webbrowser` para abrir **Wikipedia/YouTube/Google/Maps** e a lib `wikipedia` para obter resumos em **pt** e falar com `pyttsx3`.
- **TTS:** `pyttsx3` (offline) com tentativa de voz **pt-BR**. Ajustes de velocidade/volume configuráveis.

---

## 🧩 Extensões sugeridas

- **Hotword ("Ok Assistente")** com `porcupine`/`snowboy` ou detecção simples por loop sempre ativo.
- **STT offline** com `vosk` (modelo PT-BR) para funcionar sem internet.
- **Integração de APIs**: clima, calendários, WhatsApp Web, controladores de IoT.
- **NLP avançado:** usar `spaCy`/`stanza`/`transformers` para interpretação mais robusta.
- **UI**: criar um app com `PySimpleGUI`/`Tkinter` com botão "pressione para falar".

---

## ❗ Solução de problemas

- **"Não consegui acessar o microfone"**: verifique permissões do SO, se o microfone está conectado e padrão.
- **Erro de instalação do PyAudio**: veja notas acima (pipwin/portaudio).
- **STT sem internet**: o método `recognize_google` falhará; considere `vosk`.
- **Voz em inglês**: seu sistema pode não ter voz pt-BR; ainda assim o assistente falará usando a voz padrão.

---

## 📄 Licença

MIT
