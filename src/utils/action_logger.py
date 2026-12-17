import logging
import inspect

# Print actions to stdout with a clear prefix
logging.basicConfig(level=logging.INFO, format='[ACTION] %(message)s')
logger = logging.getLogger('action_logger')


def _format_target(handler):
    try:
        cls = getattr(handler, '__self__', None)
        cls_name = cls.__class__.__name__ if cls else None
        func_name = getattr(handler, '__name__', None) or repr(handler)
        # try to get source file and line for convenience
        try:
            src = inspect.getsourcefile(handler)
            line = inspect.getsourcelines(handler)[1]
            location = f" ({src}:{line})"
        except Exception:
            location = ""
        return f"{cls_name + '.' if cls_name else ''}{func_name}{location}"
    except Exception:
        return repr(handler)


def connect(signal, handler):
    """Connect a Qt signal to a handler and log the class.method when invoked.

    Usage:
        from utils.action_logger import connect
        connect(button.clicked, self.on_click)
    """
    def wrapper(*args, **kwargs):
        try:
            logger.info(_format_target(handler))
        except Exception:
            logger.info(f"{handler} called")
        # Signals sometimes pass arguments (e.g., checked bool) while the handler expects none.
        # Try calling with the provided args, otherwise fallback to calling without args.
        def _arity_mismatch(exc):
            text = str(exc)
            return "positional argument" in text or "unexpected keyword argument" in text

        try:
            return handler(*args, **kwargs)
        except KeyboardInterrupt:
            raise SystemExit
        except TypeError as exc:
            if not args or not _arity_mismatch(exc):
                raise
            return handler()

    signal.connect(wrapper)


def log_action(func):
    """Decorator to log calls to a function or bound method."""
    def wrapper(*args, **kwargs):
        try:
            handler = func
            logger.info(_format_target(handler))
        except Exception:
            logger.info(f"{func} called")
        try:
            return func(*args, **kwargs)
        except KeyboardInterrupt:
            raise SystemExit

    return wrapper
