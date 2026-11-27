import sys
import os
import logging
import asyncio
import time
import getpass
import hmac
from collections import deque
from aiograpi import Client

from ai_provider import AIProvider
from conversation_memory import ConversationMemory
from events import extract_incoming_message
from prompting import build_messages
from settings import BASE_DIR, load_settings, save_app_password
from setup_ui import collect_setup


# ====================== COOL ANIMATED BANNER ======================
def print_banner():
    banner = [
        "╔════════════════════════════════════════════════════════════════════════════╗",
        "║                                                                            ║",
        "║   ███████╗ ██████╗██╗  ██╗ ██████╗  ██████╗ ██████╗  █████╗ ███╗   ███╗   ║",
        "║   ██╔════╝██╔════╝██║  ██║██╔═══██╗██╔════╝██╔═══██╗██╔══██╗████╗ ████║   ║",
        "║   █████╗  ██║     ███████║██║   ██║██║     ██║   ██║███████║██╔████╔██║   ║",
        "║   ██╔══╝  ██║     ██╔══██║██║   ██║██║     ██║   ██║██╔══██║██║╚██╔╝██║   ║",
        "║   ███████╗╚██████╗██║  ██║╚██████╔╝╚██████╗╚██████╔╝██║  ██║██║ ╚═╝ ██║   ║",
        "║   ╚══════╝ ╚═════╝╚═╝  ╚═╝ ╚═════╝  ╚═════╝ ╚═════╝ ╚═╝  ╚═╝╚═╝     ╚═╝   ║",
        "║                                                                            ║",
        "║                              POWERED BY  D4RK                              ║",
        "╚════════════════════════════════════════════════════════════════════════════╝"
    ]

    # Cool color animation simulation
    colors = ['\033[91m', '\033[93m', '\033[92m', '\033[96m', '\033[95m']
    for i, line in enumerate(banner):
        color = colors[i % len(colors)]
        print(f"{color}{line}\033[0m")
        time.sleep(0.08)
    print("\033[1;37m" + "═" * 76 + "\033[0m")


def typing_effect(text, delay=0.03, color='\033[96m'):

    for char in text:
        sys.stdout.write(f"{color}{char}\033[0m")
        sys.stdout.flush()
        time.sleep(delay)
    print()


def show_motivation():
    quotes = [
        "Every line of code is a step toward immortality.",
        "Build what others believe is impossible.",
        "Legacies are written in code, not words."

    ]
    print("\033[1;93m" + " MOTIVATION FOR THE BUILDER " + "\033[0m")
    for quote in quotes:
        typing_effect("   " + quote, delay=0.02)
        time.sleep(0.8)


# ====================== PASSWORD PROTECTION ======================
def check_password(correct_password):
    if not correct_password or correct_password == "change-this-password":
        print("First run: create an application password (minimum 8 characters).")
        password = getpass.getpass("Create password: ")
        confirmation = getpass.getpass("Confirm password: ")
        if len(password) < 8:
            print(" Password must be at least 8 characters.")
            return False
        if not hmac.compare_digest(password, confirmation):
            print(" Passwords do not match.")
            return False
        try:
            save_app_password(password)
        except (RuntimeError, ValueError) as exc:
            logger.error("Could not save application password (%s)", type(exc).__name__)
            print(" Could not save the password to .env.")
            return False
        print(" Application password saved. Continuing setup.")
        return True
    print("\033[1;91m" + " EchoGram is password protected" + "\033[0m")
    for attempt in range(3):
        password = getpass.getpass(f"Enter password (Attempt {attempt + 1}/3): ")
        if hmac.compare_digest(password, correct_password):
            typing_effect(" Access Granted. Welcome, DarkDevil!", delay=0.05, color='\033[92m')
            return True
        else:
            print(f"\033[91m Wrong password. {2 - attempt} attempts left.\033[0m")
    print("\033[91mToo many failed attempts. Exiting...\033[0m")
    sys.exit(1)


# ====================== CLEAN LOGGING ======================
class CleanFilter(logging.Filter):
    def filter(self, record):
        msg = record.getMessage().lower()
        if any(word in msg for word in ["none [200]", "http request", "i.instagram.com", "httpx", "httpcore"]):
            return False
        return True


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(BASE_DIR / "heart_instagram.log", encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)
logging.getLogger().addFilter(CleanFilter())
for pkg in ["aiograpi", "httpx", "httpcore"]:
    logging.getLogger(pkg).setLevel(logging.ERROR)

class HeartInstagram:
    def __init__(self, settings):
        self.cl = Client()
        self.cl.delay_range = [1, 3]
        self.cl.set_locale("en_US")
        self.cl.set_timezone_offset(-19800)
        self.settings = settings
        self.ai_provider = AIProvider(settings)
        self.memory = ConversationMemory(settings.memory_file)
        self.logged_in = False
        self.seen_message_ids = set()
        self.seen_message_order = deque()
        self.thread_locks = {}
        self.user_cache = {}
        self.rt = None

    async def login(self):
        if self.settings.session_file.exists():
            try:
                self.cl.load_settings(str(self.settings.session_file))
                await self.cl.account_info()
                self.logged_in = True
                print(" Loaded saved session")
                return True
            except Exception as exc:
                logger.warning(
                    "Saved Instagram session could not be verified (%s); sign in again",
                    type(exc).__name__,
                )
        print(" Instagram session needs setup in your browser.")
        if not await collect_setup(self.settings):
            return False
        try:
            self.settings = load_settings()
            self.ai_provider = AIProvider(self.settings)
            self.memory = ConversationMemory(self.settings.memory_file)
            self.cl.load_settings(str(self.settings.session_file))
            await self.cl.account_info()
            self.logged_in = True
            print(" Instagram login successful.")
            return True
        except Exception as exc:
            logger.error("Saved Instagram session could not be loaded (%s)", type(exc).__name__)
            print(" Instagram setup was saved, but the session could not be loaded.")
            return False

    async def _resolve_username(self, user_id: str) -> str:
        if not user_id or user_id == "0":
            return "friend"
        if user_id in self.user_cache:
            return self.user_cache[user_id]
        try:
            info = await self.cl.user_info(user_id)
            username = info.username or info.full_name or "friend"
            self.user_cache[user_id] = username
            return username
        except Exception as exc:
            logger.warning("Could not resolve Instagram username (%s)", type(exc).__name__)
            return f"user_{user_id[-4:]}"

    # ====================== EVENT HANDLER ======================
    def handle_event(self, event_type, payload):
        asyncio.create_task(self._handle_event_async(event_type, payload))

    async def _handle_event_async(self, event_type, payload):
        try:
            incoming = extract_incoming_message(event_type, payload, self.cl.user_id)
            if incoming is None:
                if event_type == "activity":
                    logger.info("Instagram activity event received")
                return

            lock = self.thread_locks.setdefault(incoming.thread_id, asyncio.Lock())
            async with lock:
                if incoming.message_id in self.seen_message_ids:
                    return
                self.seen_message_ids.add(incoming.message_id)
                self.seen_message_order.append(incoming.message_id)
                if len(self.seen_message_order) > 1000:
                    expired_id = self.seen_message_order.popleft()
                    self.seen_message_ids.discard(expired_id)

                username = await self._resolve_username(incoming.user_id)
                logger.info("Incoming DM received from @%s", username)
                messages = build_messages(
                    self.settings.prompt_file,
                    self.memory.get_messages(incoming.thread_id),
                    username,
                    incoming.text,
                )
                reply = await asyncio.to_thread(self.ai_provider.generate_reply, messages)
                await self.cl.direct_send(reply, thread_ids=[int(incoming.thread_id)])
                self.memory.append_turn(incoming.thread_id, incoming.text, reply)
                logger.info("DM reply sent to @%s", username)
        except Exception as e:
            logger.error("Message handler failed (%s): %s", type(e).__name__, e)

    # ====================== MAIN ======================
    async def run(self):
        if not await self.login():
            return
        print(f" AI provider: {self.settings.provider} ({self.settings.model})")
        print("\n" + "=" * 95)
        print("ECOGRAM INSTAGRAM BOT ")
        print("=" * 95 + "\n")
        try:
            self.rt = await self.cl.realtime_connect()
            self.cl.realtime_on("message", lambda p: self.handle_event("message", p))
            self.cl.realtime_on("direct", lambda p: self.handle_event("direct", p))
            self.cl.realtime_on("activity", lambda p: self.handle_event("activity", p))
            await self.rt.direct_subscribe()
            print(" Listening...")
            next_ping = asyncio.get_running_loop().time() + 30
            while True:
                try:
                    await self.cl.realtime_read_once()
                    if asyncio.get_running_loop().time() >= next_ping:
                        await self.rt.ping()
                        next_ping = asyncio.get_running_loop().time() + 30
                except asyncio.TimeoutError:
                    await asyncio.sleep(0.2)
                except Exception as exc:
                    logger.warning("Realtime read failed; retrying (%s)", type(exc).__name__)
                    await asyncio.sleep(3)
        except KeyboardInterrupt:
            print("\n Stopped.")
        except Exception as e:
            logger.error(f"Fatal: {e}")
        finally:
            if self.rt:
                try:
                    await self.cl.realtime_disconnect()
                except Exception as exc:
                    logger.warning("Realtime disconnect failed (%s)", type(exc).__name__)


if __name__ == "__main__":
    # Cool startup sequence
    os.system('cls' if os.name == 'nt' else 'clear')
    print_banner()

    typing_effect(" EchoGram - Intelligent Instagram Auto-Replier", delay=0.04, color='\033[95m')
    typing_effect("Developed by ", delay=0.05)
    typing_effect("   NEURAL96 & D3V1L96", delay=0.08, color='\033[91m')

    show_motivation()

    try:
        settings = load_settings()
    except ValueError as exc:
        logger.error("%s", exc)
        sys.exit(1)

    if not check_password(settings.app_password):
        sys.exit(1)

    asyncio.run(HeartInstagram(settings).run())
