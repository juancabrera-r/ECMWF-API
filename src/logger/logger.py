import logging
import os
from logging.handlers import RotatingFileHandler
import warnings
import colorama
from colorama import Fore, Style
from zoneinfo import ZoneInfo  # por si lo usas en format strings

class ColoredFormatter(logging.Formatter):
    def format(self, record):
        if record.levelno >= logging.ERROR:
            color = Fore.RED
        elif record.levelno >= logging.WARNING:
            color = Fore.YELLOW
        else:
            color = ''
        return f"{color}{super().format(record)}{Style.RESET_ALL}"

def setup_logging(config: dict):
    """
    Configura logging con consola coloreada y archivo rotativo.
    Limpia handlers previos para evitar mensajes duplicados.
    """
    colorama.init(autoreset=True)

    log_cfg = config.get('logging', {})
    level_str   = str(log_cfg.get('level', 'INFO')).upper()
    level       = getattr(logging, level_str, logging.INFO)
    fmt         = log_cfg.get('format', '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    datefmt     = log_cfg.get('datefmt', '%Y-%m-%d %H:%M:%S')
    log_file    = log_cfg.get('file', 'logs/app.log')
    max_bytes   = int(log_cfg.get('max_bytes', 10 * 1024 * 1024))
    backup_cnt  = int(log_cfg.get('backup_count', 5))
    use_color   = bool(log_cfg.get('color', True))

    # --- limpiar handlers previos (evita duplicados) ---
    root = logging.getLogger()
    for h in list(root.handlers):
        root.removeHandler(h)

    root.setLevel(level)

    # --- ensure dir ---
    os.makedirs(os.path.dirname(log_file), exist_ok=True)

    # --- file handler ---
    file_handler = RotatingFileHandler(
        log_file, maxBytes=max_bytes, backupCount=backup_cnt, encoding='utf-8'
    )
    file_handler.setLevel(level)
    file_handler.setFormatter(logging.Formatter(fmt=fmt, datefmt=datefmt))
    root.addHandler(file_handler)

    # --- console handler ---
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    if use_color:
        console_handler.setFormatter(ColoredFormatter(fmt=fmt, datefmt=datefmt))
    else:
        console_handler.setFormatter(logging.Formatter(fmt=fmt, datefmt=datefmt))
    root.addHandler(console_handler)

    # --- bajar ruido de libs verbosas (opcional) ---
    logging.getLogger("xarray").setLevel(logging.WARNING)
    logging.getLogger("cartopy").setLevel(logging.WARNING)

    # --- silenciar warning “Engine 'gini' loading failed” de xarray (opcional) ---
    warnings.filterwarnings(
        "ignore",
        message=r"Engine 'gini' loading failed",
        category=RuntimeWarning,
        module=r"xarray\.backends\.plugins"
    )

    # Devuelve el root por si quieres inspeccionar handlers
    return root
