#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Assistente Virtual em Python (PT-BR)
Requisitos principais: speech_recognition, pyttsx3, wikipedia
Opcional: PyAudio (para microfone com SpeechRecognition), gTTS (fallback TTS), vosk (STT offline)

Comandos de voz suportados (exemplos):
- "Pesquisar na Wikipedia sobre Inteligência Artificial"
- "Abrir o YouTube sobre música lo-fi"
- "Mostrar a farmácia mais próxima"
- "Que horas são?"
- "Sair" / "Parar"

Execução:
    python main.py
"""

import re
import time
import datetime as dt
import platform
import webbrowser
import urllib.parse as parse

# ====== STT (Speech to Text) ======
import speech_recognition as sr

# ====== TTS (Text to Speech) ======
import pyttsx3

# ====== Wikipedia ======
import wikipedia


def init_tts(lang_hint="pt"):
    """Inicializa o mecanismo de TTS (pyttsx3) e tenta selecionar uma voz pt-BR."""
    engine = pyttsx3.init()
    # Ajustes de velocidade/volume (opcional)
    engine.setProperty("rate", 180)  # velocidade
    engine.setProperty("volume", 1.0)  # 0.0 a 1.0

    # Tenta escolher uma voz em português, se existir
    try:
        selected = None
        for v in engine.getProperty("voices"):
            # Heurística para achar vozes PT-BR/PT
            name = (getattr(v, "name", "") or "").lower()
            lang = ""
            try:
                # voices[i].languages pode não existir em todas as plataformas
                lang = "".join(v.languages).lower() if hasattr(v, "languages") else ""
            except Exception:
                pass

            if ("portuguese" in name) or ("português" in name) or ("pt_br" in name) or ("pt-br" in name) \
               or ("brazil" in name) or ("brazilian" in name) or ("pt" in lang):
                selected = v
                break

        if selected:
            engine.setProperty("voice", selected.id)
    except Exception:
        # Se não conseguir alterar, segue com a voz padrão
        pass
    return engine


def speak(engine, text: str):
    """Fala um texto em voz alta usando o pyttsx3."""
    if not text:
        return
    engine.say(text)
    engine.runAndWait()


def listen_once(recognizer: sr.Recognizer, mic: sr.Microphone, lang="pt-BR", timeout=6, phrase_time_limit=8):
    """Captura uma fala do microfone e retorna o texto reconhecido (Google Web Speech API).
    Retorna None em caso de erro ou silêncio.
    """
    try:
        with mic as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.6)
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        # Usa o serviço do Google (gratuito, mas requer internet)
        text = recognizer.recognize_google(audio, language=lang)
        return text.strip()
    except sr.WaitTimeoutError:
        return None
    except sr.UnknownValueError:
        return None
    except sr.RequestError:
        # Sem internet ou serviço indisponível
        return None
    except Exception:
        return None


# ====================== AÇÕES/INTENÇÕES ======================

def action_open_wikipedia(query: str, engine):
    """Busca um resumo na Wikipedia e fala o resultado. Abre a página no navegador."""
    wikipedia.set_lang("pt")
    if not query:
        speak(engine, "Você quer pesquisar o quê na Wikipedia?")
        return

    try:
        summary = wikipedia.summary(query, sentences=2, auto_suggest=True, redirect=True)
        speak(engine, f"Segundo a Wikipédia: {summary}")
        # Tenta abrir a página principal correspondente
        try:
            page = wikipedia.page(query, auto_suggest=True, redirect=True)
            webbrowser.open(page.url)
        except Exception:
            # Se falhar, abre a pesquisa
            url = f"https://pt.wikipedia.org/wiki/Especial:Pesquisar?search={parse.quote(query)}"
            webbrowser.open(url)
    except wikipedia.DisambiguationError as e:
        speak(engine, "Encontrei vários resultados. Vou abrir a página de desambiguação.")
        url = f"https://pt.wikipedia.org/wiki/Especial:Pesquisar?search={parse.quote(query)}"
        webbrowser.open(url)
    except wikipedia.PageError:
        speak(engine, "Não encontrei um resultado direto. Vou abrir a pesquisa na Wikipedia.")
        url = f"https://pt.wikipedia.org/wiki/Especial:Pesquisar?search={parse.quote(query)}"
        webbrowser.open(url)
    except Exception:
        speak(engine, "Houve um erro ao consultar a Wikipedia.")


def action_open_youtube(query: str, engine):
    """Abre o YouTube com uma pesquisa opcional."""
    if query:
        url = f"https://www.youtube.com/results?search_query={parse.quote(query)}"
    else:
        url = "https://www.youtube.com/"
    webbrowser.open(url)
    if query:
        speak(engine, f"Abrindo YouTube com a pesquisa: {query}")
    else:
        speak(engine, "Abrindo YouTube.")


def action_nearest_pharmacy(engine):
    """Abre o Google Maps buscando 'farmácia perto de mim'."""
    url = "https://www.google.com/maps/search/" + parse.quote("farmácia perto de mim")
    webbrowser.open(url)
    speak(engine, "Mostrando farmácias próximas no Google Maps.")


def action_tell_time(engine):
    """Fala as horas atuais."""
    now = dt.datetime.now()
    speak(engine, f"Agora são {now.strftime('%H:%M')}.")


def action_google_search(query: str, engine):
    """Abre uma pesquisa no Google."""
    if not query:
        speak(engine, "Qual é a sua pesquisa?")
        return
    url = f"https://www.google.com/search?q={parse.quote(query)}"
    webbrowser.open(url)
    speak(engine, f"Pesquisando no Google por {query}.")


# ================ NLU SIMPLES (Regras e Regex) ================

COMMAND_PATTERNS = [
    # Wikipedia
    (re.compile(r"\b(pesquisar|procura(r)?|busca(r)?) (na|no)? ?wikipedia (sobre )?(?P<q>.+)", re.IGNORECASE), "wikipedia"),
    (re.compile(r"\b(wikip[eé]dia|wikipedia) (sobre )?(?P<q>.+)", re.IGNORECASE), "wikipedia"),

    # YouTube
    (re.compile(r"\b(abrir|abre|abr[a]|abr[aí]) (o )?youtube( (sobre|com) (?P<q>.+))?$", re.IGNORECASE), "youtube"),
    (re.compile(r"\b(youtube) (sobre|com) (?P<q>.+)$", re.IGNORECASE), "youtube"),

    # Farmácia mais próxima
    (re.compile(r"\b(farm[aá]cia(s)?)( (mais )?pr[oó]xima| perto de mim)?\b", re.IGNORECASE), "pharmacy"),

    # Horas
    (re.compile(r"\b(que horas s[aã]o|horas|me diga as horas)\b", re.IGNORECASE), "time"),

    # Pesquisa no Google
    (re.compile(r"\b(pesquisar|pesquisa|buscar|procure) (no )?google (por )?(?P<q>.+)$", re.IGNORECASE), "google"),
]


def route_command(text: str, engine):
    """Roteia o texto reconhecido para a ação apropriada. Retorna True se uma ação foi executada."""
    if not text:
        return False

    norm = text.strip()
    # Comandos de sair
    if re.search(r"\b(sair|parar|encerrar|fechar assistente)\b", norm, re.IGNORECASE):
        speak(engine, "Até mais!")
        raise SystemExit(0)

    for pattern, intent in COMMAND_PATTERNS:
        m = pattern.search(norm)
        if m:
            q = m.groupdict().get("q") if m.groupdict() else None
            if intent == "wikipedia":
                action_open_wikipedia(q, engine)
            elif intent == "youtube":
                action_open_youtube(q, engine)
            elif intent == "pharmacy":
                action_nearest_pharmacy(engine)
            elif intent == "time":
                action_tell_time(engine)
            elif intent == "google":
                action_google_search(q, engine)
            return True

    # Heurísticas simples adicionais
    if "wikipedia" in norm.lower():
        q = re.sub(r".*wikipedia( sobre| com)?", "", norm, flags=re.IGNORECASE).strip()
        action_open_wikipedia(q, engine)
        return True

    if "youtube" in norm.lower():
        q = re.sub(r".*youtube( sobre| com)?", "", norm, flags=re.IGNORECASE).strip()
        action_open_youtube(q, engine)
        return True

    if "farmácia" in norm.lower() or "farmacia" in norm.lower():
        action_nearest_pharmacy(engine)
        return True

    if "google" in norm.lower():
        q = re.sub(r".*google( por| sobre)?", "", norm, flags=re.IGNORECASE).strip()
        if q:
            action_google_search(q, engine)
            return True

    return False


def greet(engine):
    hour = dt.datetime.now().hour
    if hour < 12:
        hello = "Bom dia"
    elif hour < 18:
        hello = "Boa tarde"
    else:
        hello = "Boa noite"

    speak(engine, f"{hello}! Eu sou o seu assistente virtual. Diga um comando quando eu estiver ouvindo.")


def main():
    # Inicializa TTS
    engine = init_tts()
    greet(engine)

    # Inicializa STT
    recognizer = sr.Recognizer()

    # Dica: se tiver mais de um microfone, liste índices com sr.Microphone.list_microphone_names()
    try:
        mic = sr.Microphone()
    except Exception as e:
        print("Erro ao inicializar o microfone:", e)
        speak(engine, "Não consegui acessar o microfone. Verifique se o dispositivo está conectado e tente novamente.")
        return

    speak(engine, "Estou ouvindo. Diga 'sair' para encerrar.")

    # Loop principal
    while True:
        print("\nAguardando comando de voz...")
        text = listen_once(recognizer, mic)
        if text:
            print("Você disse:", text)
            handled = False
            try:
                handled = route_command(text, engine)
            except SystemExit:
                # Comando de sair
                break
            except Exception:
                handled = False

            if not handled:
                speak(engine, "Desculpe, não entendi o comando. Pode repetir?")
        else:
            # silêncio ou erro; continua ouvindo
            pass


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Encerrado pelo usuário.")
