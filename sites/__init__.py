from . import jjwxc
from . import talkop
from . import weibo
from . import sosad

ALL_SITES = [
    {"name": "晋江文学城", "env_key": "JJ_COOKIE", "func": jjwxc.sign},
    {"name": "TalkOP论坛", "env_key": "TALKOP_COOKIE", "func": talkop.sign},
    {"name": "微博超话", "env_key": "WEIBO_COOKIE", "func": weibo.sign},
    {"name": "废文网", "env_key": "SOSAD_COOKIE", "func": sosad.sign}
]
