import time
import sys
import threading
import random
import os

# Lazy color setup
def init_colors():
    from colorama import Fore, Style, init
    init(autoreset=True)
    return Fore, Style

Fore, Style = init_colors()

# Voice engine init (lazy import)
def init_tts():
    try:
        import pyttsx3
        engine = pyttsx3.init()
        engine.setProperty('rate', 165)
        voices = engine.getProperty('voices')
        if voices:
            engine.setProperty('voice', voices[0].id)
        return engine
    except Exception:
        # Provide a simple fallback engine with same interface
        class _DummyEngine:
            def say(self, text):
                print("[TTS disabled]", text)
            def runAndWait(self):
                pass
        return _DummyEngine()

tts = init_tts()

# Control for idle "alive" effect
idle_running = False
idle_thread = None

# Boot sound (lazy import)
def boot_sound(duration=1.5):
    import numpy as np
    import sounddevice as sd
    fs = 44100
    t = np.linspace(0, duration, int(fs * duration), endpoint=False)
    main_wave = 0.5 * np.sin(2 * np.pi * np.linspace(220, 880, len(t)) * t)
    bg_wave = 0.15 * np.sin(2 * np.pi * np.linspace(1200, 2000, len(t)) * t)
    wave = main_wave + bg_wave
    fade_in = np.linspace(0,1,int(fs*0.3))
    fade_out = np.linspace(1,0,int(fs*0.3))
    wave[:len(fade_in)] *= fade_in
    wave[-len(fade_out):] *= fade_out
    sd.play(wave, fs)
    sd.wait()

# Shutdown sound (lazy import)
def shutdown_sound(duration=1.5):
    import numpy as np
    import sounddevice as sd
    fs = 44100
    t = np.linspace(0, duration, int(fs * duration), endpoint=False)
    main_wave = 0.5 * np.sin(2 * np.pi * np.linspace(880, 220, len(t)) * t)
    bg_wave = 0.15 * np.sin(2 * np.pi * np.linspace(2000, 1200, len(t)) * t)
    wave = main_wave + bg_wave
    fade_out = np.linspace(1,0,int(fs*0.5))
    wave[-len(fade_out):] *= fade_out
    sd.play(wave, fs)
    sd.wait()

# Idle alive effect (tiny soft pings at random intervals)
def idle_effect():
    global idle_running
    import numpy as np
    import sounddevice as sd
    fs = 44100
    while idle_running:
        duration = 0.2
        t = np.linspace(0, duration, int(fs*duration), endpoint=False)
        freq = random.uniform(1300, 1800)
        wave = 0.02 * np.sin(2 * np.pi * freq * t)
        sd.play(wave, fs)
        sd.wait()
        time.sleep(random.uniform(3,6))

# Boot sequence animation with glowy loading bar + boot sound at the end
def boot_sequence():
    import time
    import sys

    # Steps for the loading bar
    steps = ["Activating voice recognition module...",
             "Loading conversational protocols...",
             "Engaging idle subroutines...",
             "Finalizing system checks..."]

    print(Fore.CYAN + "Initializing J.A.R.V.I.S. Systems...\n")

    for step in steps:
        total = 20  # length of bar
        for j in range(total + 1):
            percent = int((j / total) * 100)
            bar = Fore.CYAN + "▓" * j + Fore.CYAN + "░" * (total - j)
            sys.stdout.write(f"\r{step} [{bar}] {percent}%")
            sys.stdout.flush()
            time.sleep(0.05)
        print()
        print()  # new line after each step
        time.sleep(0.3)

    # Play the cinematic boot sound AFTER all bars
    try:
        boot_sound()
    except Exception as e:
        print(Fore.CYAN + f"Could not play boot sound: {e}")

    print(Fore.CYAN + "\nJ.A.R.V.I.S. online. Awaiting activation word: 'Jarvis'.\n")

# Speak function
def speak(text):
    print(Fore.CYAN + "J.A.R.V.I.S.:" + Style.RESET_ALL, text)
    tts.say(text)
    tts.runAndWait()

# Listen function (lazy import)
def listen():
    import speech_recognition as sr
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source)
            audio = recognizer.listen(source)
            try:
                text = recognizer.recognize_google(audio).lower()
                print(Fore.CYAN + "Heard:" + Fore.WHITE, text)
                return text
            except sr.UnknownValueError:
                return ""
            except sr.RequestError:
                speak("Network interface unavailable.")
                return ""
    except Exception as e:
        # Microphone not available or other audio error
        print(Fore.CYAN + f"Microphone/listening error: {e}")
        return ""

# Text input function
def get_text_input():
    user_input = input(Fore.CYAN + "You: " + Style.RESET_ALL).lower().strip()
    return user_input

# Open URL in guest mode
def open_url_guest(url):
    import subprocess
    import platform
    
    system = platform.system()
    try:
        if system == "Windows":
            # Chrome guest mode on Windows
            subprocess.Popen([r"C:\Program Files\Google\Chrome\Application\chrome.exe", "--guest", url])
        elif system == "Darwin":
            # macOS - Safari (no native guest mode)
            subprocess.Popen(["open", "-a", "Safari", url])
        else:
            # Linux - try Chrome first
            subprocess.Popen(["google-chrome", "--guest", url])
    except FileNotFoundError:
        # Fallback to default browser if Chrome not found
        import webbrowser
        webbrowser.open(url)

# Browser search function (lazy import) - Opens in guest mode
def browser_search(query):
    url = "https://www.google.com/search?q=" + query.replace(" ", "+")
    open_url_guest(url)
    speak(f"I've opened the search results for {query}.")

# Open ChatGPT with a prompt
def ask_chatgpt(prompt):
    import urllib.parse
    # URL encode the prompt for ChatGPT
    encoded_prompt = urllib.parse.quote(prompt)
    url = f"https://chatgpt.com/?q={encoded_prompt}"
    open_url_guest(url)
    speak(f"Opening ChatGPT with your prompt.")

# Chatbot responses
def get_bot_response(message):
    message = message.lower()
    if "hello" in message or "hi" in message:
        return "Good day. How may I assist you?"
    elif "your name" in message:
        return "I am J.A.R.V.I.S., Just A Rather Very Intelligent System, at your service."
    elif "time" in message:
        import time as t
        return "It is currently " + t.strftime("%I:%M %p")
    elif "date" in message:
        import time as t
        return "Today's date is " + t.strftime("%B %d, %Y")
    elif "system status" in message:
        return "All systems operational."
    elif "developer" in message:
        return "Sarthak Lad. I exist because of his brilliance."
    elif "thank" in message:
        return "Always a pleasure."
    else:
        return None  # unknown command, maybe browser search


def get_number_type_name(number_type):
    try:
        import phonenumbers
    except ImportError:
        return "Unknown"

    type_map = {
        phonenumbers.PhoneNumberType.FIXED_LINE: "Fixed Line",
        phonenumbers.PhoneNumberType.MOBILE: "Mobile",
        phonenumbers.PhoneNumberType.FIXED_LINE_OR_MOBILE: "Fixed Line or Mobile",
        phonenumbers.PhoneNumberType.TOLL_FREE: "Toll Free",
        phonenumbers.PhoneNumberType.PREMIUM_RATE: "Premium Rate",
        phonenumbers.PhoneNumberType.SHARED_COST: "Shared Cost",
        phonenumbers.PhoneNumberType.VOIP: "VoIP",
        phonenumbers.PhoneNumberType.PERSONAL_NUMBER: "Personal Number",
        phonenumbers.PhoneNumberType.PAGER: "Pager",
        phonenumbers.PhoneNumberType.UAN: "UAN",
        phonenumbers.PhoneNumberType.VOICEMAIL: "Voicemail",
        phonenumbers.PhoneNumberType.UNKNOWN: "Unknown"
    }
    return type_map.get(number_type, "Unknown")


def geocode_phone_location(location):
    try:
        import geocoder as geo
    except ImportError:
        return None, None, "Geocoder package is unavailable. Install geocoder for location lookup."

    try:
        g = geo.arcgis(location)
        if not g.ok:
            try:
                g = geo.google(location)
            except Exception:
                g = None
        if not g or not g.ok:
            try:
                g = geo.bing(location)
            except Exception:
                g = None
        if not g or not g.ok:
            return None, None, "Could not geocode the location with available providers."
        return g.lat, g.lng, None
    except Exception as e:
        return None, None, f"Location lookup failed: {e}"


def track_mobile_number(mobile_number):
    try:
        import phonenumbers
        from phonenumbers import carrier, timezone, geocoder as ph_geocoder
    except ImportError:
        return "Phone tracking requires the phonenumbers package. Install it to use this feature."

    try:
        parsed_number = phonenumbers.parse(mobile_number)
        if not phonenumbers.is_valid_number(parsed_number):
            return "Invalid phone number."
    except Exception as e:
        return f"Unable to parse the number: {e}"

    country_code = parsed_number.country_code
    national_number = parsed_number.national_number
    number_type = phonenumbers.number_type(parsed_number)
    carrier_name = carrier.name_for_number(parsed_number, "en")
    time_zones = timezone.time_zones_for_number(parsed_number)
    is_possible = phonenumbers.is_possible_number(parsed_number)
    formatted_e164 = phonenumbers.format_number(parsed_number, phonenumbers.PhoneNumberFormat.E164)
    formatted_national = phonenumbers.format_number(parsed_number, phonenumbers.PhoneNumberFormat.NATIONAL)
    formatted_international = phonenumbers.format_number(parsed_number, phonenumbers.PhoneNumberFormat.INTERNATIONAL)
    location = ph_geocoder.description_for_number(parsed_number, "en")
    if not location:
        location = "Unknown"

    results = []
    results.append(f"Country Code: +{country_code}")
    results.append(f"National Number: {national_number}")
    results.append(f"Number Type: {get_number_type_name(number_type)}")
    results.append(f"Is Valid: True")
    results.append(f"Is Possible: {is_possible}")
    results.append(f"Formatted (E.164): {formatted_e164}")
    results.append(f"Formatted (National): {formatted_national}")
    results.append(f"Formatted (International): {formatted_international}")
    results.append(f"Approximate location: {location}")
    if carrier_name:
        results.append(f"Carrier: {carrier_name}")
    if time_zones:
        results.append(f"Time zones: {', '.join(time_zones)}")

    if location != "Unknown":
        lat, lng, geo_error = geocode_phone_location(location)
        if lat is not None and lng is not None:
            results.append(f"Latitude: {lat:.6f}")
            results.append(f"Longitude: {lng:.6f}")
        else:
            results.append(geo_error)
    else:
        results.append("Location not found for this number.")

    return "\n".join(results)


def mobile_tracker():
    speak("Entering mobile tracker. Type a number with country code or 'exit' to return.")
    while True:
        mobile_number = input(Fore.CYAN + "Enter a mobile number (with country code, e.g., +1234567890) or type exit: " + Style.RESET_ALL).strip()
        if mobile_number.lower() == "exit":
            speak("Exiting mobile tracker.")
            return

        details = track_mobile_number(mobile_number)
        print(details)
        time.sleep(1)


def get_battery_status():
    def format_time(seconds):
        if seconds is None or seconds < 0:
            return None
        minutes = seconds // 60
        hours = minutes // 60
        minutes = minutes % 60
        if hours > 0:
            return f"{hours} hour{'s' if hours != 1 else ''} and {minutes} minute{'s' if minutes != 1 else ''}"
        if minutes > 0:
            return f"{minutes} minute{'s' if minutes != 1 else ''}"
        return "less than a minute"

    try:
        import psutil
        battery = psutil.sensors_battery()
        if battery is None:
            return "Battery information is unavailable."
        percent = int(battery.percent)
        plugged = "plugged in" if battery.power_plugged else "not plugged in"
        time_left = None
        if battery.secsleft not in (psutil.POWER_TIME_UNLIMITED, psutil.POWER_TIME_UNKNOWN, None):
            time_left = format_time(battery.secsleft)
        if time_left:
            return f"Battery is at {percent}% and {plugged}. Estimated time remaining: {time_left}."
        if battery.power_plugged:
            return f"Battery is at {percent}% and {plugged}. Charging time remaining is unavailable."
        return f"Battery is at {percent}% and {plugged}. Time remaining is unavailable."
    except ImportError:
        import platform
        if platform.system() == "Windows":
            try:
                import ctypes

                class SYSTEM_POWER_STATUS(ctypes.Structure):
                    _fields_ = [
                        ("ACLineStatus", ctypes.c_ubyte),
                        ("BatteryFlag", ctypes.c_ubyte),
                        ("BatteryLifePercent", ctypes.c_ubyte),
                        ("SystemStatusFlag", ctypes.c_ubyte),
                        ("BatteryLifeTime", ctypes.c_ulong),
                        ("BatteryFullLifeTime", ctypes.c_ulong),
                    ]

                status = SYSTEM_POWER_STATUS()
                if not ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(status)):
                    return "Battery information is unavailable."
                if status.BatteryLifePercent == 255:
                    return "Battery information is unavailable."
                plugged = "plugged in" if status.ACLineStatus == 1 else "not plugged in"
                battery_life = status.BatteryLifeTime
                time_left = None
                if battery_life != 4294967295:
                    time_left = format_time(battery_life)
                if time_left:
                    return f"Battery is at {status.BatteryLifePercent}% and {plugged}. Estimated time remaining: {time_left}."
                if plugged == "plugged in":
                    return f"Battery is at {status.BatteryLifePercent}% and {plugged}. Charging time remaining is unavailable."
                return f"Battery is at {status.BatteryLifePercent}% and {plugged}. Time remaining is unavailable."
            except Exception:
                return "Battery information is unavailable."
        return "Battery information is unavailable. Install psutil for enhanced battery reporting."

# Boot JARVIS
boot_sequence()

# Map of keywords to websites
website_map = {
    "youtube": "https://www.youtube.com",
    "lichess": "https://lichess.org",
    "twitter": "https://twitter.com",
    "google": "https://www.google.com",
    "github": "https://github.com",
    "my soundboard": "https://www.myinstants.com/en/index/us/",
    "youtube music": "https://music.youtube.com",
    "chess.com": "https://www.chess.com",
    # add more sites as needed
}


def main():
    # Voice Mode: Standard voice activation
    global idle_running, idle_thread

    while True:
        heard = listen()

        if "jarvis" in heard:
            idle_running = True
            idle_thread = threading.Thread(target=idle_effect)
            idle_thread.start()

            speak("Online and ready. What shall I do first?")

            while True:
                user_input = listen()
                if not user_input:
                    continue

                # Sleep mode
                if "stop listening" in user_input or "standby" in user_input:
                    speak("Understood, entering standby mode.")
                    idle_running = False
                    if idle_thread:
                        idle_thread.join()
                    break

                # Exit mode
                if "exit" in user_input or "power down" in user_input:
                    speak("Commencing full shutdown.")
                    idle_running = False
                    if idle_thread:
                        idle_thread.join()
                    try:
                        shutdown_sound()
                    except Exception as e:
                        print(Fore.CYAN + f"Could not play shutdown sound: {e}")
                    sys.exit()

                # Open website or file if user says "open <site>" or "open file <filename>"
                if user_input.startswith("open "):
                    command = user_input.replace("open ", "").strip()
                    if command.startswith("file "):
                        filename = command.replace("file ", "").strip()
                        parent_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
                        matches = []
                        for root, dirs, files in os.walk(parent_dir):
                            for file in files:
                                if file.lower() == filename.lower():
                                    matches.append(os.path.join(root, file))
                        if len(matches) == 0:
                            speak("No file found with that name.")
                        elif len(matches) > 1:
                            speak("Multiple files found with that name. Please be more specific.")
                        else:
                            try:
                                os.startfile(matches[0])
                                speak(f"Opening {filename}")
                            except Exception as e:
                                speak(f"Could not open the file: {e}")
                    else:
                        site_name = command.lower()
                        url = website_map.get(site_name)
                        if url:
                            open_url_guest(url)
                            speak(f"Opening {site_name}")
                        else:
                            speak(f"I don't have a URL for {site_name}.")
                    continue

                # Browser search if first word is 'search'
                if user_input.startswith("search"):
                    query = user_input.replace("search", "").strip()
                    if query:
                        browser_search(query)
                    else:
                        speak("Please provide a search query.")
                    continue

                # Ask ChatGPT if first word is 'ask'
                if user_input.split()[0] == "ask":
                    prompt = " ".join(user_input.split()[1:]).strip()
                    if prompt:
                        ask_chatgpt(prompt)
                    else:
                        speak("Please provide a question or prompt.")
                    continue

                # Mobile tracker request
                if ("track" in user_input or "lookup" in user_input) and ("number" in user_input or "mobile" in user_input or "phone" in user_input):
                    mobile_tracker()
                    continue

                # Battery status request
                if "battery" in user_input:
                    speak(get_battery_status())
                    continue

                # Normal chatbot responses
                response = get_bot_response(user_input)
                if response:
                    speak(response)
                else:
                    speak("Command not recognized.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(Fore.CYAN + "\nInterrupted by user. Exiting.")