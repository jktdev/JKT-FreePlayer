#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
#    JKT FreePlayer — Modern Obsidian Glass Desktop Media Player & yt-dlp Frontend (v1.8.0)
#    Required Notice: Copyright © 2026 jktdev (https://github.com/jktdev)
#    Website: github.com/jktdev
#
#    SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
#    Licensed under the PolyForm Noncommercial License 1.0.0.
#    Free for personal and non-commercial use; commercial use or resale is prohibited.
#    Full license terms: https://polyformproject.org/licenses/noncommercial/1.0.0/
#

"""Standalone single-file distribution of JKT FreePlayer v1.8.0."""

from __future__ import annotations

import os
import re
import sys
import logging
import shutil
import signal
import subprocess
import threading
import stat
import tempfile
import time
import webbrowser
import hashlib
import platform
import zipfile
import html
import json
import math
import locale
from logging.handlers import RotatingFileHandler
from urllib.parse import urlparse, quote, parse_qs
from collections import OrderedDict, deque
from typing import Callable
from io import BytesIO
from concurrent.futures import ThreadPoolExecutor


# ══════════════════════════════════════════════════════════════════════════════
# Configuration, Platform Flags, Embedded Icons & Palette
# ══════════════════════════════════════════════════════════════════════════════

IS_WINDOWS: bool = sys.platform == "win32"
IS_MAC: bool = sys.platform == "darwin"
IS_LINUX: bool = sys.platform.startswith("linux")
IS_WAYLAND: bool = IS_LINUX and (
    os.environ.get("XDG_SESSION_TYPE", "").strip().lower() == "wayland"
    or bool(os.environ.get("WAYLAND_DISPLAY"))
)

# ── Embedded Icon (base64) ──────────────────────────────────────────────────
_ICON_B64_32 = "iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAYAAABzenr0AAAI+ElEQVR42l2YW6hu11XHf2PMub7rvnz77JOTY3t6etHGmKRJTE+NVDD1QgOWQqFeiCgIgg9CH0Vf6uFQkNBH8UX6ZDGoVKg+FIpYvIT6oBXbpgTTJiGXkyY5l71P9t7fbc05xvBhrpMWP1jMb641vzn+Y4z/HOs/PmH4XAW9Bg7wF/fcs/PA9OCR+Wj6gRx6kJNkVaVLiqqiXYKcSV3X5qqQEpqVBIBCp0TurC6md3x395U3j4+/8/PPPHMCcPXqVb127ZoDyI8b/6PDw92P+PSPL3TT356Nxx+cdZlOhKxCSkpKSh4MasrknMgpoaqICKqCaEKGuedEnYzYzKbI+cUrsdh/5vv/+/zTv/SVr5zdBSF3jf/B5ODygzr+2iPT3YeqCiUMxb1LGpoSqkKnQqdKEkFF6ETJSVFRFFAVkjTjICAQooKI6mzKwYM/zeoDl757dLr91H1fvHY9rl7V9AkQeP/4/lS+8bG897B59OamHUhKLfZZVVNqo6akKSXNw5hU25iSZk0qKancHVNSTUlEFfoSJy+/WvY1vScuHj7xKw8/9Fcfnk49/RvEL2f5w4/L7u8tLBcLHyVCRAQUmjN3Q6yIgIi8GwVEUH7kuYQQCAmBaGsVUBEZjUbp5PUflnv2di/N5jvXF0//2bcUkD3Jv3MY2au7SkAAEUBASAvlsB+IECI4wzogBKI9HVjFQEVBAyTabY9gNB7p+uXXXG/f+V0Avczs4oR0Xw7RCFRdwAU8EIfmX0PgIviwYdA8lQGFoZgoNuBwGkiPGMA2ZCKq29Va5ejOfd/75G+cywcd947QXQcMRLmLuHkaCKHCtGWEXoRRwNyCmoKqQgTMCaZmiCrJQcIbcBFU2tyAdRKsGpwu9+fIhawlTbtOlAgCp6KkAJNoOQUKwotdh6jynlK5noRV13FoxgWHpMGrZmxnc6L0TLpMNxq3uKXE3bTmbc+lTS/eCWz6XGw7zRmoIvQJ3JtBE2k5jWCE8Px2y5+fm7Kzs8PnX7vBV0X4l4vneepoyedO17wQlS+c2+PkcM79L93k9cuX0IMF2Z0UgebMJmcun57xxZdvQAheK9L3klu+go06GhCqNCYGEkEN545VpFa0FIo7xSD1hQxQKl+eKNd3Z/zCG2/zxLbypbffYnz7FnW+iyz28Rs38c2auaRG4gjEHQoMAKCIIBqIOp1AFxDmRHXwwN2p7jgNWO/GrBj/VHv+4/y9LE7O+K3lmnPTGZ9bbdHNkr89MN44t+DJsxVP3DnlYDJl240hhHAhpEYDEEEfjd5JQAU6ouXOjAgn3DEzqgdVnGzOD6znG4sZXiufuXXMB7sxawkenc5Ypo6syqb03NuNuTJTbmtQ3Ya60E5LHrVgU5B3T3ZPC012x7QdPR8ARAQW0PWFb89GrCL4KYRPW2KZHIAeo5hhBrVW3IyNVQpKR4umiEDp0btFo0hQpB2/PQ9mZngEeOODuWFu4I6HU9zoa0XMeCMnnju/YH/dU4Zo+XDVWrEwgsDDsQiMwKxxQAGMoAR4CMcK/7ybePbclP3qmAdY4N5+5BaEBdUM2facv3Gb05NTvjxJbHJHt60UdyIczLFasWG9mdG704fjbkBBM1ADCmAe/Ds9fzlPfO3CAjvc43ypvJ1hq0oqlVGtWATLcB7dFJ6607NztuR72zVfXczZ6yu9WQPrTq2GeaW6Ud2xaM/Mg1Ig10Y3SgRbgsmm5+Im82Y+4wuHUy5o4dsZtipcWm6ZF+hHEB4sUB7oxjx0Z8U3xx1/P9/h4/MZh5sNN3HMBLfaDMZQli0QFTIKHSgUPITehRrC+xjxk8dLuuWK75ye8vVJ4kiFn1iu+dSyshRl5cba2tUl5WOeOHey4tX1ii/NMxXYVmdjlVXp2dZCcaO4NW6YUxEKHZnc4SFUF0KCiXb8rMH5m0uORmssKYchXCFzXjPrcD66rDzQH/NoGrMkcZ8onz3peX11m8VkxE0ZUxAeX/Y8tr3Nw6MxJyjhg+ZLYBr03agVIgsoEYS2KjWXjvulQ4vTVZilxCgJtxK8MR+jMmU3wbJ3XojgaNLhzHk8nPete7bujEP4xTRiAqi1/VM0J92Cqk5JlZxre/EYgTtAA5IFRJUQYS0gIbylyt8tRnx4bRjwiAovjRMvzjIf2lT+YTblN7vElaMV5q3YmAhYoAjW/EfEiS6gG7Vj6AgWENFAuAfVofqPTkeNwDyYVueJM+czJ5WfO6tsgCuryuffXPPe5ZZnsyIVvIWVKIGXwItBcaQ6FMeqSY2t5JrBrAmKwIeCESRvaigLVIG+lQMq8I+LRK+ZXz8uzKvzPzsj/vS9O1zPwWePe7beJJVHiyjaCJ6DQbwGuGMrl3wi1m8JDwmtg3JJEYMma8VZVVCC7aBufu1Gz9ycPYQ7045zfeXKOz2f9OByH6wlGHtgIWQCqaAEIYIB4Q7V7B3o81Hub2yqn4HsOREB0lISdBKoBTKIlGTBhY2hZmh1CsJ+Ue7p4aNnPWsVeqADPJx1Vt7qEuOmz9mxYLcvkSXJqt+e3tqubgigv6oH3/qZ2H/EIkIkkkRTcEp7OyYGFazQDSo3S5BFGAGdBIlgRDAenotCUeG53RHLpLgI96+Nh9/ZmOYsL9nyv39/e/NxBfwt+mdus1EduNMEZ+OAB1SCEkG1YDsQsgDFnW0EvdPIG1AjWGfh2f0xL8wyBMyqQQRnEoSKv20b/YGt/noQ1CgweSzt/udjvv/gLHK/xbsEItI0QWsRonkOpKEvaFGATmBM0xAjaUyLJBQVOqCLwJE4DC2l9qNny/Fz/2Wbx5+EbRqUfN+N5OunYU/OyffOySIIGfWEeIJol4YikULenSeRSEi7L20+DolJSCxqxI7DJESmFvLDuk3/Wt95/oUcn/6m2a1PDH3P0M7iB7B/Mc3/5EJMntqne/+cRNcEOtIqaGs2aJ2GQuOIOGngSybI4sNasHBOMW56eeXNqH/zyv726RePOLlr88f6mHZj+L73oTz5yEjSZSXvaMQgXNK7Gzug2FDJvNVbv/tzAwUV8WJ2tnJ/7fvwXeD0//8V8H8RbVbf5wHxQwAAAABJRU5ErkJggg=="
_ICON_B64_64 = "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAbN0lEQVR42tWbW6xlaXHff1XfWvtybn36zOnL3GFmPMHTw0QY29hkbIwlFFCsWLE1RE6kWAryix3lIc5Dnmg6D35wrEgRShQlJDJGju2ZCIcYI0WAYWSMMQwZxSMNAWxghmn3dPf05dz2Za31VeXhq7X27rEJJG/eUvfZl7X3Wl99Vf/6V9V/wXd/yNOQHJS/Jg+/eFH9qafS93Ks/N8+vAj6L8E8Xn/kkUfu2znxt9aVPj7R+g0q7CvsTkSniJAkoXHaJIIKoEpCSKqYKCQhiUJKiMRzFURAVJDyJRBISe64TBEBHCRhSenEl17Xh7YxutE43yL7C7bonrvwiY++1B9v73+/yqVL9v9sgKchvRcyInxo//6f3ULfty3642fGG5vbo5pRVSNJMUAoixWNv6mirF3QpOUIkVhgNSxUNaEqoAkVAXFctHyOIArFMsWqoiCq5ZhK8bpCRjUyHWGjMW1SDpvFvFm2f7iYzT504SO//gyAP/10kve+N3/PBugX/yun7/nRffNf29f67fujCV7VmEg2wd0NdxeApMUIIo6KklQGL0gqSH8ikeHzFM9VBFGl91cHqrgs741GeAmCuA1XbpowEWQ0cplOYGtL6rOn09Z950Dg9o3bn7t69fov/9Bv/cYXv5MR5K9w++oSdBd3z//ibmP/5sE0qqbjaUaV1joVQcSdCicJqKaySC1uKyJUZbWoCEmgFimLobi6SvlMESoRVBVEEDyMFR4joKLFLFogSLx4ChTvcwF1MHfcnU7FfWfbRo88xNkn3pROjk+aq6+8+kuP/YcPfugzFy9W77x0qVtfb/qrFv/Pt878i9NN/tfn0kROTzatNUueO61BRiIkd5LGAlVj5wURjYuGhFDFTotq7HJZmIoiEq+1vOfafybh9qw8REBEUaQYQqQgspSQUFWkSkhSKlGhabR55aoevnotbzx0f3X2/Lm/+3MPP3r7h3/tV//4MxcvVh9+9ln7Sx7wFKRnIP/TzbP/YLfNv3l/NeoeHO+kNnei4ujgyo6LoKnEqBJu3mOAKkIxiKqWxWrZ7YTHzsqws0mEBGG84ikJHxarXs4n4UEWOEgYHAwRxYcU4CBCVqFtW/Lmpu+/+8fzZGO7+upX/+xn3vKhf/u7/tRTSZ55Jg8GuAj6AfBf2j3/QHXSvPAGqTcfn5wid6YqDp4hSfFCWYGTpOLiIpSFqw67lWKLNN5LsYgEpFisUMIh0e98CSHFUV+FVY5jiuOXExoeYVMW4fFXwjgZR1Rou452e9vOvecnOT4+uf3tKzcufOINZ64BXLp0yRTgxbIGz/PuV/ZMtx+RDZOFacqOZkes/NXsqDliEadeLO599HofxY7HhVDAMna2fA9AywFl59zBLRYkqBdP8EBFjfOI94t0klOuw/sspGh8rgGk2jl1SlS3D/XmF56zc9tbe7vKxUuXLtkHLlwoSHUR9BLYL+7c94jPTl58XKbp+9mQpZvUUhDG1WJ3QJPiCqSC+qIa7i64KhreoL2HRDYwEarYfSSQPuI9eUmZPS/QyBjFyMWkFsdqxH/xgIILIoL3pg9XEC/HOI6JsDD3nR95C1ZV82+8dPnRt//+M5cvXryoeiWAcL6Y/dyWa31ex9a6FcrhXngHEuhbdkUcMCfeAiFi0OO14OJl16T/UOiE4UJNehByTIuByg/ZcA7tyYyuzu19tPchhCPud6Q18ZIdevKgoiQzmb9yJe+NJxunp6OfAfgAqN4NGWDh9renUrHjKu5e3E7AiBQjTo7nuSwVH1JRv5vKKkGVR+dOXotvRwej0v+OB8ErkIa5l9/twyiOTn3YSfkrHt+PrfcwtA02j8zhTpUUu3kg+XjmU+M9ALz4ouslsJ8/9eBuNrmwpVUJz7h4dUguJFPcIJkPJ1aHZKwQWIRkhQi5pH4vcAKQ3FAjiExxbzziuU9rEMCnuIDrCiP6+Ce8T2Jhbnbn5+FhihScMUPcCxgvG5kfHkvq2seffuyxkTzzTFaAWXd4vzq726SSVYYLFDQ2U3s+7iDmxTUcMEje090AtyBC/d4lBzUJcqSxq8Ft0QBSMDMswqakSfCoRAaPFlm96n/HB5PGwhnCove6ksyyLGczUtuef+iee84TgMmik/NJhLGqdRFlpmDiWLhzyb9xQhVcwTVYmAomTqdCVobyySTcswewPoqDtREg1bmR3Yv7F6ZRACwW0ac+ed1GqJfXhTlqLF6KZ1rZKHUK/wCSIzZb+NikHi30DEAVP3aqQpi4uOMRU0MNNoBSn28jgYODBREQd0iCabkktKQyjd3NPT2OnG9AcgNVRBLi/XkN7/czWGAfkslX76mXSnPFDSJlCrgXfmLhoahHtlCsbX3sSVJudgcD0NlGkpoqjF4QuFxQF4VOMoHkrP0maFSDXtKhIOyZMzYvQJaUWV3RWImXXXcmVtJOp8KiSrQuq8zhRqWJ3exU1hUG6I6Px2g2qi5DUsT6XBALDytJvHbAs2FVYpkkQDzCIpuLOV3bbA4G8JLZh9TkrJ3AQaSgMl5yar8l/TFuhXUtzPjoSKknEyqtaNuGNx/NuWc65Vpu+XRdMZ5MQZycjbcfzTk7HrHIhgKjuuLbsyUf25iwsbNJUsFTxfLyZTb29hjt7uHZqVIqZTcgVYW4IapYNnBFxWiAU9dv8LZFJlVKtuAJZrgZ0loaDGAluWACrULlkInCJlbqaQ1zgorqYALBHP7XYsZv7J5mcmoH3JiMdrh79gr35MwLsxM+fO8+G6e2Mc+MU81DB9/mnpxBS65vl0t+vZ3z3Llz7FQVXlVwsuDRo5u8cP8+p/e2yG1LSokUNJmoKvtr6zNLOxnzRDvnbZdvQz3G3HARsllhnfEoHpBcMOhEaNXAS8pLDi6KSVlkFmMF/8UI4o4C82y81LXUbcd4sSB3HbXASIXjtuVK2zJuO0aLOTlnJlMYJ8VxsjtbJJ45POCLD5xnP2e0y9zMM975rW9z/3iDFxYNevsQ3BAtGEJUi+alWFPpOYVj8zl11yJJsAhB+jAwh1w2veSanAK1nU6gEyer00lB4ywUlI7vWh/jXlhUh7OguHFBcPCkdOY0XcaiY5SHzNB7UEHtSoRvHZ/w33c22drcxLrMSVLuvnqNvzfZ5LrCwoyFKgsR5iJ0moIzCJISWYSFKk1KLESZq3LQ84S1ekOCM6TC/yILYI4nzMpiq/iOSWFVpbFRKg8NNogXNuZ9+jLDczmBuQ2xZjgJp3Ipr63QazOnM0cUloslH7KWk3Pn2WozViWOr7/GP1l07G1vUc2P2X/lMuPr18nupJyZ1SPskUcYpQRJsdkc+9rXGNU1lQojdx4dbUK9RSdWuko9YXcnR06v+lgwHAvqm4PQSOR3wTApMe9edq6QLBsQ3IAuaCzug5egipvjngfmZjnjVlw/mfMHixnP37PPbpR/t5sl77p5wJNbp7jatTwxmnBvVnI47YYrnzme8dWuZVIlmmzsCPwdElOpATibEt+XauYYHnzBXEsNk/MQAsUASYmgwikhoEFINEhAZr329qFQUnMskFLDumY+HGOeaV2jdijeYRidZTY08eezE357e8Lm1ibSdZxUFWevvMo/rGsWAlMz3liPuHc8KS6M0naZPw6DmtlQT1zY3Oau0ZS5ZaZSwLoJiFe0sCO3KDLWQJAclNGNTvrGg68KC4XRWu4rRMQKM7TYcY2qzH3oz7kb2de8wlcs0IGTZsFHk3Fw1z6nm5Y8qmlu3eIfLTs2tzdZWqaOBsw4uklZnENxKpFi4GxYdKM3SOw41PTFUnQqRHEp16v4HQbQgoEFJfMasPX/em5gIgUMpVRdElb3QNfynkdVZkO8u5Vwci3e4dnosrEpwu/bks/ubbPtBWRvzGa85+Yhf6uecpwzJkoHYIYPO1dAzGL3zY1sGXWnMi+h27MZK9dqHs+jcMIy5LwyQMqlWMiimJVNbUULYlNc3cM4QefJa7uZXSKm4+N4v7hn9BTiQ48TLN157txp6lGNdR1Nlfj+wxN+vlNm0Xgl51h8LLqQkEBywSwXI1jxhB7mskcFE4XTUHv0Tuwl+a7SYCG3QXJKJjCxcGEnU9xXgkyYhBUGd7aBGVpf1VkYIT7NSMR/CZV52+KpRnPxIGtbHnz8MbpqxEaX0ZJvI30xGKHPLEoAbWQbD2zJAbRuPW33Af2tX4c5FllA+0iI2oZOituXf1F/SdDhviMUcd/HUt8jWFHNAn45uIFkC6OFO+I0ywXWdbiUHpEuG754fMiXHn2AzUVLFT9vfVqNEPDe7YNxmBk53NnDwKxVlLZqlhVOE98PGrAaeHr00DI92SlunkXKKIqEOmyZM+1r87WQ6AnGurtZxF3fTO13zKJ74zhLczozUqo4unqdT56a8PL2BrvLjpQtcvaqU5TXKhXPK4N0lsOp+1qm7HZ2J/eeHFhQNi5zRwi42LCpHnV5ltLHG5mznTsqz3y1zlzWzFbEYgGWYIfRMcpEJ9hWBu16AhWLMisZh+uv0R4eYgKVO1+59hqffOO92LJjnCNnR4ybWfCP4oVmq/O4RUvNijHcom8Zi++GQB062Ws8oLQW6QaW70M7KyF8ftTy9a0RR6Oav9je4mePlzzx0i2aKkrNaH03nguaGGEMI4UnaTT5cu/KKaEnJ7zr9pw/XTRc3tpgMyUWB4d8anubHzyzyxOv3WYxrWmxGMKkkoKj0WF9Gozr7hxyzqtQkNKp7hu0uIbxO6zr5I4QwGUVMxHTOTtX2gWfr5wvTMZ8w4zZyYyj+++lq5yNmP6YOwmYV0qjigT/9iYz7VoEp1vLGpjT5My7b8/40TTl0UWmOjiiwalVuXLtGr97313MRNjIDJmgCVc3X4v5CIHi9DmALowzrMcgF9zIOO7yOh7QI7hB9tLWyuI0GK96RhdLNnNXSMliwZe94/k3PciprmXXnT0XblnDVzZHaFWRzcgCm13LTmc0Megw6VtgzmaqeAuJvZR4REc8cOuYZtkUbF4u+ZN2yWfvuYvpclk4hznkYrzs0HkeALJwgrLzPSxlYehhuFm09GzgBncYYGhPB3q27jRAEzO+7aZDlg0mQl3VvPyNb/Lbezv8zoU38uxG4pOb8JHTY17d3KDKxT2XwPn5gl0qjuOkYquUVlpvyibC6VTzWAsbB4c0DrUkjq/f4ON3bXJtOmantSjhfQWgJquCyzKWHQvW2U+UPBvZnA4K+puTrRRvd1LhtXZyLoYqMWSwIXDaEqcOj7k5HlOrMKLiK1//Ol/b3MD3NjA3xGBkhnvGNKFNw5OzTPaaZh35g45bhhqnAk6rcm8a8cjRguc3lqRxTZWNrxwd83v37POP/+wvqFL8jkIOJHczsvRt20JHu5LjqZCYLUTux4dWvIvSVelODwAhu2JewLAMPJQJiV1NPLAwtg9us4xG5qiq0VlDWraMmo46dzHFUY7ahicPZryZmiMVMn3vsG/jRTfJysBlLHBXVfF9XnHX4RENQqoq8uERn5pW/O/9U2w1HS0FUNtcwkjvaIsT6S7TudEGGzTLQahWRKgTyKTXh0AJsa6vCj06t1Jxl1Sc1ZoHDxv2X7uFNwsajK5SclWTU00rysw6mM/5yYMZ77IRCynGzA6tQyPGPGcWODPPLLyQLQG2RThT1Tw0a7GTk6gFhJdu3eI/7o65iVEZLHOZNpk6x23LPHfMPXPQNCwCLAtVz2TrwvBS0qZbAUiEHM5f9SAow6RWyEFPJVQbEyr2oxN+am68trzFrVFNM6pYhCBias5+azzuFX9Dx1QqNMGN5w4bIrzpxtEwBXp4PGZLEodWdAUjhz0RHtbE4sYRCz2hjt8+Px1zezxls81kLXXEWRPeduUGSYXtSnlkNEK1ZmHRt9BVX3wo6AzEDENJla8MkAYEkEgbq967RD9/6hV3o2ykzI4rtnS6ZcbVqFF2VDmjE3Y0oZQdtxh8ugp7XvE2T4zE2RLhTKtUqiyDgqvCpin3Sc2OViGIgo0k3J0Vz5l5PwwReINUPKQVDmwj3GcVmoTWnNojY/QdDCmDnAwFIxSazJ0eYEEkupgJdFZEDhqQWgk4iV1XTklVFF0xh6+lyGHG0XiSmAcmYIozVdj1FNogGIeypPHSbtuIS52Ks5tqsjhZjVaErIoadBjqgmZhW5TNaqUwqWNhtQRB6nyQ3iSHrIU2lwYwwQc6XtcSg468MtxaK6kUSuVv7TEqV6j6iZBIKLt8YJMTF14ZK8+f3mQcgKVrI9OcEk/emLH0zBfObDOxYkwJInZGlbc2LfuHMw7WwMrMSEClpQOlkaoFIWWPBoYWYmc2lOf99Mot42mlShtCQFyGMiOiaGgxD8OBMMJ6AdWjOl6muTa00p2rKny+zmy4sJBCTlK01mZqPJ6Uk5z5A81sR7fXIlWMFf7HxpT31okfuHHATBR1I8VsTiwEGmUWUhYUShSsyEd8mBiVMp+4TnOPUd3gASlqdi0lZtT6ShE6WMSea0Ftlb7oKYKI1KdNdxJlEcsYlmxmZ0OUd95astN1mKxEVGcb46u1sG3OpsC7by853WaapHxps+IblfJfpxMenowYnzSYlTogNJWDVkD7XsfqP3rhDqwGtH1HyivvQW+FASvthQ/a2F6ZSu9Zwea8jAn7yfYwm9PhvfCEvhwV54mFc37htGpU7pC0TGpGGlNhuNDC3QsHNc62Df95f8qBZf5clL+ZC7tMxuCdHhfoshJJKf3GhfO6xaDWMVesM6Qe7LTOBKMERkmDzsOKdWNE1neVNOqFtIYfMpARj+5NwYpe6fHq1piTUYUp1CpM28z5eVdAK86fsiOdlVAaFUltzkbTgrtGY8SHlG3ed6JX42yPvsG6OhUrYIlZsN08VIN3gGA/6bN19WWMn/t5vQQ+iIV2N2I696OnXhXiTucSMwTnd3YUl4qEMFP4wZnyvnlLgyNmuCS+dGrCqa0x80p4PhkzYDcb9y9aFpSmyrAJDCFNxot+Mrbd1kBTfCh2h7V49qGLVAF0WAgjbM0TfJC75vAEoh2ewuWzRYaQfi4PVkhFoa2yaqWfO2mo4jdbnNOdMEcDNIXsmU9MShNGKNlmp+n46dstd2VnAdSsmprrXiehCcgRGromkuo9plxXNHBM7swCGVm2obn0aHvbmiAxuWJig7tKECSJDNG7Wj9idvFIl4V+iSR+6tDZXrY0KoyjW3vkIZXyAuVPHrVMs5Ed9sy4sHT2MpwAta+aroMSbHguq6wUmGBIEDzWZhFR7Zoxh2Y1GxQ5bGLXKpdoVPay0wKSyctcoBcqaQRDtjKZDZ1jCRBzjDLK6mNx6c5GxFkb8ptRP2PMTlLnyePM+UVDTgmNomXZnzuEVrYWhknKOC5MP+gLB7mcRYoOjy2gjMy6lpn4wUofoH5t4R2dj7RajRUK+YnnnQiChcKziF3ymmaQEEwXs5cWeIeySGWXO7eIWSNb6P9cmAPzVMSUx+ocU5obKcROqe/eRai5e2GFWnjHKMhIT9t7TiPuhQF6PyyR8F7TWbt0G3F9MICOFy83s+p4Tt6aSt3Lk2Nq5r14uxRKMUbvsTvFe8HhcCt1RCfCbudcuN0wQRl1ThutKwns6HBOZ+GHj1om3jFp87AYDerba7N61Vfu2SdCJ8I3p1WR56XETnZuJ2GcjS5VvGHeUDelMSvmkJJ31slRs7j5ymj3MqtqAf8R3X7uHt946wNs5NYt9RzApWCquK1J1YYxCgpD2uzF0CjxXKiD9GQpA5EqkFiizqhUGEf9YVJG6SnGbIlCtzWyi5iTYo5Q4dwcJf7b6QkPdplXphOmTccUJ5lhdc17r83QNkdWc6hHeW5NutaefO4X2ls/dhG0egekZ0sofeo2y7ee9bErsatS3EnXNEPST3371zE5Vla9No2OkkvZJY1Fqa+kc317rCWwB2eEB6BZ6VOLlNqkH8gKNEkZeVSs7vzYScPUjc3sjAxOkrKNMKf0HaYRylkEw/ywmXO7kk/Swk+A6rPhy61Wv3mbxq4zVw2Jq/laSQnDlGVoMEnpw3nMCnM/jfEV6KxGWwyq0TyMy0px01suG4PypBdaWhRYJk5TwWd2x3xsb8Jz2yP2zPjGqOKgHuPuvJaEcVWxdOOmalGISWnEqCa/1i70FVt083r6WwCfLXJI7ClIX25vveCkj12RpS6l6+qYDOeYFvm6QnMQkAmr4ZAOTKIfQlgwQwsxRP9bXRjYo1nR11x5mE3IUJ5nvMwpQ75zApxuMi/Xyhe2x3y7Eq4oHEsBxCvq3FS4pdCG3EcQjqzLl9tjvaXyzPuPLn/9KUiXVsPvAvZvGe883Gb7032rR4/7tnYuJeJkTZ1JryH0oVwWYW2UUgqiIih1Up/rpcR7L2UvMvpV6kxBwRWnFsp0WKASjztKSmNlmeC0Oa+OlBY43xnHKmwFR7mpwq4V0lRlYyNDhdqXmlvcoJn71uTNHzw4+NYHQC4FbwPwpyB9Oi9vnEvTqwvJP916152TsbqI2HqlJTIovWWlHR00pRIVpKxhxrritBRNa5q2dTK0Lssrt0GENNYGQebYigftNMZeW7BgKwtqRR+w35ZRXpWNkSsqyb/c3rarLNOyHv/Cvz85fPZFSP8uQn+4aepF8HdA9UVbPncujetj7CeO6fwMI6s8adfXiuEN+pduOOsFzFZ6C32lxprKe+2OsOFVn2JDIb5SffdS2CisVrpNNKpN016j6H3TO8IVKlE6I/9Re5PLLNKiHr//w4vjD74Dqk8Ms+HX3TX2UuDBZ6z59Nl6Ojv0/K6btDoRyTskL0N0GYbCvTR1fadl0JoPN8dEslyTscqqAhQE0x5HVv7S03Dpf1v6GyjWTN7fIuNe7lQrd5y4I/bNvPDPdQfpVe1MU/3P/svy5FefgrS++O9442R/B9nj1dY7EP5Vcv2hXa844yN2vM4j1GuUNCzfB5dWSvxKKDh7Zxb3YrpB3ivD3aUI1FHCpkh3GjdIVCHNS1LIURVNUR3CpWhQGpwjz3LVlunlvOQWGVf5E03VL//e4viP+jV9z7fO9l+4CPqxeufvd+7vU5e3j0nTKcrElTqmx+l1aCBrGBB3BLDWWxlubFodV3h+CQcbCq3BYL4myxVHexrmRudO484S48QzS3yuST43TvV/+vj8+GlE/Dst/rvePB3XOYzV3zo5/UBn9gNi/lgr/oC43CUiG1KmXOthIesTm7TqzK1hhSNFJ+lCES45IGo98RI1xxUv02YlZuxhWHXwTmCO+I3KeWmk6cWRTv7nxxe3Xl6/AfzS2hr+fx7yDoLB/jV5XAR9Kuqi73bs/wHKEt7zzwD36QAAAABJRU5ErkJggg=="

COLUMNS         = 5
RESULTS         = 50
STATIC_TW       = 216          # fixed thumbnail width in static mode (16:9)
STATIC_TH       = 122          # fixed thumbnail height in static mode (16:9)
CANVAS_PAD_L    = 6
CANVAS_PAD_R    = 14
MAX_HEIGHT      = 1080
THUMB_CACHE_MAX = 200
MAX_HISTORY     = 30
MAX_THUMB_PX    = 25_000_000
GRID_BATCH_SIZE = 15
UPDATE_INTERVAL = 86400

__version__ = "1.8.0"
DONATE_URL  = "https://ko-fi.com/jktdev"  # Support page URL

_ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[a-zA-Z]|\r")
_SUB_CYCLE = ("none", "el", "en")
_SUB_LABELS = {"none": "💬 OFF", "el": "💬 EL", "en": "💬 EN"}
_SUB_ISO639_2 = {"el": "ell", "en": "eng"}
_UNAVAILABLE_TITLES = {
    "[deleted video]",
    "[private video]",
    "[unavailable video]",
    "deleted video",
    "private video",
}


# ── Pro Obsidian Glass Palette ───────────────────────────────────────────────
BG_APP           = "#0a0b0e"
BG_CANVAS        = "#0b0d11"

BAR1_TOP         = "#1d2028"
BAR1_BOT         = "#111319"
BAR2_TOP         = "#14171e"
BAR2_BOT         = "#0e1015"

CARD_TOP         = "#1c2029"
CARD_BOT         = "#12151c"
CARD_BDR_TOP     = "#3b4254"
CARD_BDR_BOT     = "#1d212b"

CARD_H_TOP       = "#242936"
CARD_H_BOT       = "#171b24"
CARD_H_BDR_TOP   = "#66c7be"
CARD_H_BDR_BOT   = "#2c3d46"

GLASS_BTN_TOP    = "#282d39"
GLASS_BTN_BOT    = "#191c24"
GLASS_BTN_BDR_T  = "#4a5266"
GLASS_BTN_BDR_B  = "#232834"

GLASS_BTNH_TOP   = "#333949"
GLASS_BTNH_BOT   = "#202530"
GLASS_BTNH_BDR_T = "#6ee6d8"
GLASS_BTNH_BDR_B = "#324950"

GLASS_BTNP_TOP   = "#171a22"
GLASS_BTNP_BOT   = "#222733"

ACCENT_TOP       = "#8af4e6"
ACCENT_BOT       = "#4bc4b8"
ACCENT_BDR_T     = "#c7fff8"
ACCENT_BDR_B     = "#3a9c93"

ACCENT_H_TOP     = "#a8fbf0"
ACCENT_H_BOT     = "#62d8cc"

CLR_ACCENT       = "#7ef2e3"
CLR_GOLD         = "#ffd98a"
CLR_TEXT         = "#eef1f6"
CLR_SUBTEXT      = "#98a2b3"
CLR_MUTED        = "#626b7c"
CLR_CHANNEL      = "#8bb8ff"
CLR_CHANNEL_H    = "#b8d5ff"
CLR_DANGER       = "#ff8a80"
CLR_POPUP_BG     = "#12161f"
CLR_POPUP_HEAD   = "#181d29"
CLR_POPUP_HOVER  = "#1f2b38"
CLR_POPUP_BDR    = "#384659"


# ══════════════════════════════════════════════════════════════════════════════
# Dependency Check & Rotating Logging Setup
# ══════════════════════════════════════════════════════════════════════════════

def _check_dependencies():
    """Checks required Python dependencies at startup and shows helpful installation instructions."""
    missing = []
    tk_ok = True
    try:
        import tkinter as _tk  # noqa: F401
    except Exception:
        tk_ok = False
        missing.append("tkinter")
    try:
        import requests as _req  # noqa: F401
    except Exception:
        missing.append("requests")
    try:
        from PIL import Image as _img, ImageDraw as _draw, ImageTk as _itk  # noqa: F401
    except Exception:
        missing.append("Pillow (PIL / ImageTk)")

    if not missing:
        return

    pip_pkgs = []
    if "requests" in missing:
        pip_pkgs.append("requests")
    if "Pillow (PIL / ImageTk)" in missing:
        pip_pkgs.append("Pillow")

    lines = [
        "JKT FreePlayer — Missing required Python libraries:",
        f"  • {', '.join(missing)}",
        "",
    ]
    if IS_WINDOWS:
        if pip_pkgs:
            lines.append(f"Windows (pip):    py -m pip install {' '.join(pip_pkgs)}")
        if "tkinter" in missing:
            lines.append("Windows (tk):     Reinstall Python with 'tcl/tk and IDLE' selected.")
    else:
        lines.append("Debian / Ubuntu:  sudo apt install python3-tk python3-pil python3-pil.imagetk python3-requests")
        lines.append("Arch Linux:       sudo pacman -S tk python-pillow python-requests")
        lines.append("Fedora:           sudo dnf install python3-tkinter python3-pillow python3-pillow-tk python3-requests")
        if pip_pkgs:
            lines.append(f"or via pip:       python3 -m pip install {' '.join(pip_pkgs)}")

    msg = "\n".join(lines)
    try:
        sys.stderr.write(msg + "\n")
    except Exception:
        pass
    if tk_ok:
        try:
            import tkinter as _tk
            from tkinter import messagebox as _mb
            _r = _tk.Tk()
            _r.withdraw()
            _mb.showerror("JKT FreePlayer — Missing dependencies", msg)
            _r.destroy()
        except Exception:
            pass
    sys.exit(1)


def _init_logging():
    logger = logging.getLogger("JKTFreePlayer")
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    try:
        if IS_WINDOWS:
            base = os.environ.get("APPDATA") or os.path.expanduser("~")
            log_dir = os.path.join(base, "JKTFreePlayer")
        elif IS_MAC:
            log_dir = os.path.join(os.path.expanduser("~"), "Library", "Application Support", "JKTFreePlayer")
        else:
            base = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
            log_dir = os.path.join(base, "JKTFreePlayer")
        os.makedirs(log_dir, exist_ok=True)
        log_path = os.path.join(log_dir, "JKTFreePlayer.log")
        handler = RotatingFileHandler(log_path, maxBytes=1_048_576, backupCount=3, encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
        logger.addHandler(handler)
    except Exception:
        logger.addHandler(logging.NullHandler())
    return logger


_LOG = _init_logging()

_check_dependencies()

import requests
import tkinter as tk
from tkinter import font as tkfont, messagebox
from PIL import Image, ImageDraw, ImageTk


# ══════════════════════════════════════════════════════════════════════════════
# Subprocess Registry, Temp-File Tracker & Update Sync
# ══════════════════════════════════════════════════════════════════════════════

_YTDLP_COPY_LOCK = threading.Lock()
_YTDLP_COND = threading.Condition()
_ytdlp_active: int = 0
_ytdlp_updating: bool = False
_deno_updating: bool = False

_PROC_LOCK = threading.Lock()
_ACTIVE_PROCS: set[subprocess.Popen] = set()

_TEMP_LOCK = threading.Lock()
_TEMP_PATHS: set[str] = set()


def is_ytdlp_busy() -> bool:
    """Returns True if yt-dlp is currently executing or updating."""
    with _YTDLP_COND:
        return (_ytdlp_active > 0) or _ytdlp_updating


def is_deno_updating() -> bool:
    """Returns True if Deno is currently performing an atomic binary swap."""
    with _YTDLP_COND:
        return _deno_updating


def try_begin_ytdlp_update(is_closing=None) -> bool:
    """Waits for any active Deno swap and acquires exclusive yt-dlp update mode."""
    global _ytdlp_updating
    with _YTDLP_COND:
        while _deno_updating and not (is_closing and is_closing()):
            _YTDLP_COND.wait(timeout=30)
        if (is_closing and is_closing()) or _ytdlp_active > 0 or _ytdlp_updating or _deno_updating:
            return False
        _ytdlp_updating = True
        return True


def end_ytdlp_update() -> None:
    """Releases exclusive yt-dlp update mode and wakes waiting callers."""
    global _ytdlp_updating
    with _YTDLP_COND:
        _ytdlp_updating = False
        _YTDLP_COND.notify_all()


def try_begin_deno_update(is_closing=None) -> bool:
    """Acquires exclusive Deno swap mode when yt-dlp and updaters are idle."""
    global _deno_updating
    with _YTDLP_COND:
        if (is_closing and is_closing()) or _ytdlp_active > 0 or _ytdlp_updating or _deno_updating:
            return False
        _deno_updating = True
        return True


def end_deno_update() -> None:
    """Releases exclusive Deno swap mode and wakes waiting callers."""
    global _deno_updating
    with _YTDLP_COND:
        _deno_updating = False
        _YTDLP_COND.notify_all()


def _register_temp(path):
    if path:
        with _TEMP_LOCK:
            _TEMP_PATHS.add(path)


def _unregister_temp(path):
    if path:
        with _TEMP_LOCK:
            _TEMP_PATHS.discard(path)


def _cleanup_all_temps():
    with _TEMP_LOCK:
        paths = list(_TEMP_PATHS)
        _TEMP_PATHS.clear()
    for p in paths:
        try:
            if os.path.isdir(p):
                shutil.rmtree(p, ignore_errors=True)
            elif os.path.exists(p):
                os.remove(p)
        except Exception:
            pass


def _strip_ansi(text):
    if not text:
        return ""
    return _ANSI_RE.sub("", text)


def _subprocess_kwargs(new_group=False):
    kw = {}
    if IS_WINDOWS:
        if hasattr(subprocess, "CREATE_NO_WINDOW"):
            kw["creationflags"] = subprocess.CREATE_NO_WINDOW
    elif new_group:
        kw["start_new_session"] = True
    return kw


def _register_proc(proc):
    if proc is None:
        return
    with _PROC_LOCK:
        _ACTIVE_PROCS.add(proc)


def _unregister_proc(proc):
    if proc is None:
        return
    with _PROC_LOCK:
        _ACTIVE_PROCS.discard(proc)


def _terminate_proc(proc):
    """Cleanly terminates a process and its entire child process tree (Windows & POSIX)."""
    if proc is None:
        return
    try:
        if proc.poll() is not None:
            return
    except Exception:
        return

    if IS_WINDOWS:
        try:
            subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=5,
                **_subprocess_kwargs(),
            )
        except Exception:
            pass
        try:
            if proc.poll() is None:
                proc.kill()
        except Exception:
            pass
    else:
        try:
            pgid = os.getpgid(proc.pid)
            if pgid != os.getpgrp():
                os.killpg(pgid, signal.SIGTERM)
                try:
                    proc.wait(timeout=1.5)
                except subprocess.TimeoutExpired:
                    os.killpg(pgid, signal.SIGKILL)
            else:
                proc.terminate()
                try:
                    proc.wait(timeout=1.5)
                except subprocess.TimeoutExpired:
                    proc.kill()
        except Exception:
            try:
                proc.terminate()
                proc.wait(timeout=1.0)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass


def _terminate_all_procs():
    with _PROC_LOCK:
        procs = list(_ACTIVE_PROCS)
        _ACTIVE_PROCS.clear()
    for p in procs:
        _terminate_proc(p)


class _YtdlpUse:
    """Prevents yt-dlp execution from conflicting with background self-updates (yt-dlp / deno)."""

    def __enter__(self):
        global _ytdlp_active
        with _YTDLP_COND:
            while _ytdlp_updating or _deno_updating:
                _YTDLP_COND.wait(timeout=30)
            _ytdlp_active += 1

    def __exit__(self, *_):
        global _ytdlp_active
        with _YTDLP_COND:
            _ytdlp_active = max(0, _ytdlp_active - 1)
            _YTDLP_COND.notify_all()


def _wait_if_ytdlp_updating():
    with _YTDLP_COND:
        while _ytdlp_updating or _deno_updating:
            _YTDLP_COND.wait(timeout=30)


# ══════════════════════════════════════════════════════════════════════════════
# Runtime Environment Discovery & Subprocess Sanitization
# ══════════════════════════════════════════════════════════════════════════════

def _app_base_dirs():
    dirs = []
    if getattr(sys, "frozen", False):
        dirs.append(os.path.dirname(os.path.abspath(sys.executable)))
        meipass = getattr(sys, "_MEIPASS", "")
        if meipass:
            dirs.append(meipass)
    dirs.append(os.path.dirname(os.path.abspath(__file__)))
    dirs.append(os.getcwd())
    seen, unique = set(), []
    for d in dirs:
        if d and d not in seen:
            seen.add(d)
            unique.append(d)
    return unique


def _is_executable(path):
    if not path or not os.path.isfile(path):
        return False
    try:
        if os.path.getsize(path) <= 0:
            return False
    except OSError:
        return False
    return IS_WINDOWS or os.access(path, os.X_OK)


def _is_dir_writable(dir_path):
    """Reliable directory writability check on Windows (NTFS) & Linux."""
    if not dir_path or not os.path.isdir(dir_path):
        return False
    tmp_path = None
    try:
        fd, tmp_path = tempfile.mkstemp(prefix=".jkt_wtest_", dir=dir_path)
        os.close(fd)
        return True
    except Exception:
        return False
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except Exception:
                pass


def _common_tool_dirs():
    """Additional standard tool installation directories on Windows, macOS & Linux."""
    dirs = []
    home = os.path.expanduser("~")
    dirs.append(os.path.join(home, ".deno", "bin"))
    if IS_WINDOWS:
        local_app = os.environ.get("LOCALAPPDATA", "")
        roaming_app = os.environ.get("APPDATA", "")
        prog_data = os.environ.get("ProgramData", r"C:\ProgramData")
        prog_files = os.environ.get("ProgramFiles", r"C:\Program Files")
        prog_x86 = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
        if local_app:
            dirs.extend([
                os.path.join(local_app, "Microsoft", "WinGet", "Links"),
                os.path.join(local_app, "Programs", "mpv"),
                os.path.join(local_app, "Programs", "ffmpeg", "bin"),
            ])
        py_ver = f"Python{sys.version_info.major}{sys.version_info.minor}"
        if roaming_app:
            dirs.append(os.path.join(roaming_app, "Python", py_ver, "Scripts"))
        if sys.executable:
            dirs.append(os.path.join(os.path.dirname(os.path.abspath(sys.executable)), "Scripts"))
        dirs.extend([
            os.path.join(home, "scoop", "shims"),
            os.path.join(prog_data, "chocolatey", "bin"),
            os.path.join(prog_files, "mpv"),
            os.path.join(prog_x86, "mpv"),
            os.path.join(prog_files, "ffmpeg", "bin"),
            r"C:\mpv",
            r"C:\ffmpeg\bin",
        ])
    elif IS_MAC:
        dirs.extend([
            "/opt/homebrew/bin",
            "/usr/local/bin",
            "/opt/local/bin",
            os.path.join(home, ".local", "bin"),
            "/Applications/mpv.app/Contents/MacOS",
            os.path.join(home, "Applications", "mpv.app", "Contents", "MacOS"),
        ])
    else:
        dirs.extend([
            os.path.join(home, ".local", "bin"),
            os.path.join(home, ".local", "share", "flatpak", "exports", "bin"),
            "/usr/local/bin",
            "/snap/bin",
            "/var/lib/flatpak/exports/bin",
        ])
    return dirs


def _find_tool(name, extra_candidates=None):
    exe_names = [f"{name}.exe", f"{name}.com", f"{name}.cmd", f"{name}.bat"] if IS_WINDOWS else [name]
    for base in _app_base_dirs():
        for exe in exe_names:
            for candidate in (os.path.join(base, "bin", exe), os.path.join(base, exe)):
                if _is_executable(candidate):
                    return candidate
    if extra_candidates:
        for candidate in extra_candidates:
            if _is_executable(candidate):
                return candidate
    found = shutil.which(name)
    if found:
        return found
    for d in _common_tool_dirs():
        for exe in exe_names:
            candidate = os.path.join(d, exe)
            if _is_executable(candidate):
                return candidate
    return None


def _utf8_env(extra_tools=()):
    """Returns an environment with guaranteed UTF-8 (critical for non-ASCII filenames on Windows)."""
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    env.setdefault("DENO_NO_UPDATE_CHECK", "1")
    extra_paths = []
    for tool in extra_tools:
        if tool:
            d = os.path.dirname(os.path.abspath(tool))
            if d and d not in extra_paths:
                extra_paths.append(d)
    if extra_paths:
        cur_path = env.get("PATH", "")
        env["PATH"] = os.pathsep.join(extra_paths) + (os.pathsep + cur_path if cur_path else "")
    return env


def _is_bundled_tool_path(path):
    """Checks whether a binary belongs to a packaged app bundle / AppImage (never matching os.getcwd())."""
    if not path:
        return False
    try:
        abs_path = os.path.abspath(path)
    except Exception:
        return False
    bases = []
    if getattr(sys, "frozen", False):
        bases.append(os.path.dirname(os.path.abspath(sys.executable)))
        meipass = getattr(sys, "_MEIPASS", "")
        if meipass:
            bases.append(meipass)
    appdir = os.environ.get("APPDIR", "")
    if appdir:
        bases.append(appdir)
    for base in bases:
        try:
            abs_base = os.path.abspath(base)
            if os.path.commonpath([abs_path, abs_base]) == abs_base:
                return True
        except Exception:
            continue
    return False


def _clean_system_env(extra_tools=(), for_tool=None):
    """Strips PyInstaller/AppImage library & Python overrides before invoking external binaries (Linux/macOS/Windows)."""
    env = _utf8_env(extra_tools)
    if for_tool and _is_bundled_tool_path(for_tool):
        return env

    meipass = getattr(sys, "_MEIPASS", None)
    appdir = os.environ.get("APPDIR", "")
    is_packaged = bool(getattr(sys, "frozen", False) or meipass or appdir)
    if not is_packaged:
        return env

    if IS_WINDOWS:
        env.pop("PYTHONHOME", None)
        env.pop("PYTHONPATH", None)
        return env

    if IS_MAC:
        for var in ("PYTHONHOME", "PYTHONPATH", "DYLD_LIBRARY_PATH", "DYLD_FALLBACK_LIBRARY_PATH"):
            env.pop(var, None)
        return env

    if not IS_LINUX:
        return env

    if "LD_LIBRARY_PATH_ORIG" in env:
        orig = env["LD_LIBRARY_PATH_ORIG"]
        if orig:
            env["LD_LIBRARY_PATH"] = orig
        else:
            env.pop("LD_LIBRARY_PATH", None)
    elif "LD_LIBRARY_PATH" in env:
        bundle_roots = [os.path.abspath(p) for p in (meipass, appdir) if p]
        kept = []
        for entry in env["LD_LIBRARY_PATH"].split(os.pathsep):
            if not entry:
                continue
            try:
                abs_e = os.path.abspath(entry)
                if any(os.path.commonpath([abs_e, br]) == br for br in bundle_roots):
                    continue
            except Exception:
                pass
            kept.append(entry)
        if kept:
            env["LD_LIBRARY_PATH"] = os.pathsep.join(kept)
        else:
            env.pop("LD_LIBRARY_PATH", None)

    for var in (
        "PYTHONHOME",
        "PYTHONPATH",
        "GTK_PATH",
        "GIO_EXTRA_MODULES",
        "GDK_PIXBUF_MODULE_FILE",
        "QT_PLUGIN_PATH",
        "QT_QPA_PLATFORM_PLUGIN_PATH",
    ):
        env.pop(var, None)
    return env


def _open_url(url):
    """Opens an HTTP(S) URL in the default browser with a clean environment (safe for Linux AppImage/PyInstaller)."""
    if not url or not isinstance(url, str):
        return
    clean_url = url.strip()
    try:
        parsed = urlparse(clean_url)
    except Exception:
        _LOG.warning("Blocked malformed URL in _open_url: %r", clean_url[:120])
        return
    if parsed.scheme.lower() not in ("http", "https") or not parsed.netloc:
        _LOG.warning("Blocked non-HTTP(S) URL in _open_url: %r", clean_url[:120])
        return
    if IS_LINUX:
        opener = shutil.which("xdg-open")
        if opener:
            try:
                subprocess.Popen(
                    [opener, clean_url],
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    env=_clean_system_env(),
                    start_new_session=True,
                )
                return
            except Exception:
                _LOG.debug("xdg-open failed for %s", clean_url, exc_info=True)
    try:
        webbrowser.open(clean_url)
    except Exception:
        _LOG.debug("webbrowser.open failed for %s", clean_url, exc_info=True)


def _apply_windows_dark_titlebar(win):
    """Enables the dark title bar on Windows 10/11 (DWMWA_USE_IMMERSIVE_DARK_MODE)."""
    if not IS_WINDOWS:
        return
    try:
        import ctypes
        win.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(win.winfo_id()) or win.winfo_id()
        val = ctypes.c_int(1)
        for attr in (20, 19):
            res = ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, attr, ctypes.byref(val), ctypes.sizeof(val)
            )
            if res == 0:
                break
    except Exception:
        pass


def _safe_replace(src, dst, retries=12, delay=0.12):
    """Atomic file replacement with retry/backoff for transient locks (Windows Defender/Explorer)."""
    last_err = None
    for attempt in range(retries):
        try:
            os.replace(src, dst)
            return
        except PermissionError as e:
            last_err = e
            if attempt + 1 >= retries:
                break
            time.sleep(delay * (1 + attempt * 0.35))
        except OSError as e:
            winerr = getattr(e, "winerror", None)
            if IS_WINDOWS and winerr in (5, 32, 33) and attempt + 1 < retries:
                last_err = e
                time.sleep(delay * (1 + attempt * 0.35))
                continue
            raise
    if last_err is not None:
        raise last_err


def _run_capture(cmd, timeout=None, env=None, proc_hook=None):
    """Runs a subprocess with process registry tracking, clean environment, and timeout termination."""
    if env is None:
        tool_path = cmd[0] if (isinstance(cmd, (list, tuple)) and cmd) else None
        env = _clean_system_env((tool_path,) if tool_path else (), for_tool=tool_path)
    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        **_subprocess_kwargs(new_group=True),
    )
    _register_proc(proc)
    if proc_hook:
        proc_hook(proc)
    try:
        stdout, stderr = proc.communicate(timeout=timeout)
        return subprocess.CompletedProcess(cmd, proc.returncode, stdout, stderr)
    except subprocess.TimeoutExpired:
        _terminate_proc(proc)
        try:
            proc.communicate(timeout=2)
        except Exception:
            pass
        raise
    finally:
        if proc_hook:
            proc_hook(None)
        _unregister_proc(proc)


def _enable_windows_dpi_awareness():
    """Enables High-DPI awareness on Windows (Per-Monitor V2 → V1 → System) before tk.Tk()."""
    if not IS_WINDOWS:
        return
    try:
        import ctypes
        # Windows 10 1703+ / Windows 11: DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2 (-4)
        try:
            if ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4)):
                return
        except Exception:
            pass
        # Windows 8.1 / 10: PROCESS_PER_MONITOR_DPI_AWARE (2)
        try:
            hr = ctypes.windll.shcore.SetProcessDpiAwareness(2)
            # S_OK (0) or E_ACCESSDENIED (0x80070005 / -2147024891: already set via manifest)
            if hr in (0, -2147024891):
                return
        except Exception:
            pass
        # Windows 7 / 8 fallback
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass
    except Exception:
        pass


# ══════════════════════════════════════════════════════════════════════════════
# External Tool Discovery (mpv, yt-dlp, ffmpeg, Deno + SHA-256)
# ══════════════════════════════════════════════════════════════════════════════

_DENO_DL_LOCK = threading.Lock()
_deno_dl_failed_until: float = 0.0
_deno_installed_at: float = 0.0

_DENO_VERIFY_LOCK = threading.Lock()
_DENO_OK_CACHE: dict[tuple[str, int, int], bool] = {}
_YTDLP_FLAGS_LOCK = threading.Lock()
_YTDLP_FLAGS_CACHE: dict[tuple[str, int, int], str] = {}

def find_mpv():
    appdir = os.environ.get("APPDIR", "")
    extras = []
    if appdir:
        extras.extend([
            os.path.join(appdir, "mpv", "usr", "bin", "mpv"),
            os.path.join(appdir, "mpv", "mpv"),
            os.path.join(appdir, "usr", "bin", "mpv"),
        ])
    if IS_MAC:
        home = os.path.expanduser("~")
        extras.extend([
            "/Applications/mpv.app/Contents/MacOS/mpv",
            os.path.join(home, "Applications", "mpv.app", "Contents", "MacOS", "mpv"),
            "/opt/homebrew/bin/mpv",
            "/usr/local/bin/mpv",
        ])
    found = _find_tool("mpv", extras)
    if not found and IS_LINUX:
        found = _find_tool("io.mpv.Mpv")
    return found


def _user_ytdlp_dir(create=False):
    if IS_WINDOWS:
        base = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA") or os.path.expanduser("~")
        d = os.path.join(base, "JKTFreePlayer", "bin")
    else:
        d = os.path.join(os.path.expanduser("~"), ".local", "share", "JKTFreePlayer", "bin")
    if create:
        os.makedirs(d, exist_ok=True)
    return d


def _is_portable_app_bin_path(path):
    """Checks whether a binary resides inside the app's own portable bin/ directory (excluding os.getcwd())."""
    if not path:
        return False
    try:
        abs_path = os.path.abspath(path)
    except Exception:
        return False
    bases = []
    if getattr(sys, "frozen", False):
        bases.append(os.path.dirname(os.path.abspath(sys.executable)))
    try:
        bases.append(os.path.dirname(os.path.abspath(__file__)))
    except Exception:
        pass
    for base in bases:
        try:
            abs_bin = os.path.abspath(os.path.join(base, "bin"))
            if os.path.commonpath([abs_path, abs_bin]) == abs_bin:
                return True
        except Exception:
            continue
    return False


def find_ytdlp():
    exe_name = "yt-dlp.exe" if IS_WINDOWS else "yt-dlp"
    user_exe = os.path.join(_user_ytdlp_dir(create=False), exe_name)
    extras = []
    appdir = os.environ.get("APPDIR", "")
    if appdir:
        extras.extend([
            os.path.join(appdir, "usr", "bin", exe_name),
            os.path.join(appdir, "bin", exe_name),
            os.path.join(appdir, exe_name),
        ])
    extras.append(os.path.join(os.path.expanduser("~"), ".local", "bin", "yt-dlp"))
    bundled = _find_tool("yt-dlp", extras)

    # Copy to a writable user bin directory so `yt-dlp -U` works on Windows
    # bundled/portable .exe builds and Linux AppImage / read-only app bundles
    # (never staging .cmd/.bat/pip shims or touching system /usr/bin/yt-dlp).
    is_win_stageable_exe = (
        IS_WINDOWS
        and bool(bundled)
        and bundled.lower().endswith(".exe")
        and (_is_bundled_tool_path(bundled) or _is_portable_app_bin_path(bundled))
    )
    should_stage = bool(
        bundled
        and os.path.abspath(bundled) != os.path.abspath(user_exe)
        and (is_win_stageable_exe or (not IS_WINDOWS and _is_bundled_tool_path(bundled)))
    )
    # Auto-recover if a previous `yt-dlp -U` was interrupted leaving a .old or 0-byte file
    with _YTDLP_COPY_LOCK:
        if not _is_executable(user_exe):
            old_exe = f"{user_exe}.old"
            if _is_executable(old_exe):
                try:
                    _safe_replace(old_exe, user_exe)
                except Exception as exc:
                    _LOG.debug("yt-dlp staging to user bin skipped: %s", exc)

        ytdlp_busy = is_ytdlp_busy()

        if should_stage and not ytdlp_busy:
            need_copy = not _is_executable(user_exe)
            if not need_copy:
                try:
                    need_copy = os.path.getmtime(bundled) > os.path.getmtime(user_exe)
                except Exception as exc:
                    _LOG.debug("yt-dlp staging to user bin skipped: %s", exc)
            if need_copy:
                tmp_exe = None
                try:
                    user_dir = _user_ytdlp_dir(create=True)
                    fd, tmp_exe = tempfile.mkstemp(prefix=".ytdlp_stage_", dir=user_dir)
                    os.close(fd)
                    shutil.copy2(bundled, tmp_exe)
                    if not IS_WINDOWS:
                        try:
                            os.chmod(tmp_exe, os.stat(tmp_exe).st_mode | 0o755)
                        except Exception:
                            pass
                    _safe_replace(tmp_exe, user_exe)
                    tmp_exe = None
                except Exception as exc:
                    _LOG.debug("yt-dlp staging to user bin skipped: %s", exc)
                finally:
                    if tmp_exe and os.path.exists(tmp_exe):
                        try:
                            os.remove(tmp_exe)
                        except Exception:
                            pass

    if (should_stage or not bundled) and _is_executable(user_exe):
        return user_exe
    return bundled


def find_ffmpeg():
    return _find_tool("ffmpeg")


def _verify_deno_status(path):
    """Checks whether a deno binary can execute on this system.

    Returns:
      - "ok"        : verified working (cached)
      - "invalid"   : binary cannot run on this OS/arch or returned non-zero (cached)
      - "transient" : timeout / temporary file lock (NOT cached, binary must NOT be deleted)
    """
    if not _is_executable(path):
        return "invalid"
    try:
        st = os.stat(path)
        key = (os.path.abspath(path), st.st_mtime_ns, st.st_size)
    except OSError:
        return "transient"
    with _DENO_VERIFY_LOCK:
        if key in _DENO_OK_CACHE:
            return "ok" if _DENO_OK_CACHE[key] else "invalid"
    try:
        env = _clean_system_env((path,), for_tool=path)
        env["NO_COLOR"] = "1"
        r = _run_capture([path, "--version"], timeout=15, env=env)
        ok = (r.returncode == 0 and "deno" in (r.stdout or "").lower())
        if not ok:
            _LOG.warning(
                "Deno binary failed verification (%s): rc=%s %s",
                path, r.returncode, (r.stderr or "").strip()[:200],
            )
    except subprocess.TimeoutExpired:
        _LOG.warning("Deno verification timed out (%s); treating as transient", path)
        return "transient"
    except PermissionError as exc:
        _LOG.warning("Deno verification transient lock (%s): %s", path, exc)
        return "transient"
    except OSError as exc:
        if getattr(exc, "errno", None) in (11, 13, 26):  # EAGAIN, EACCES, ETXTBSY
            _LOG.warning("Deno verification transient OS error (%s): %s", path, exc)
            return "transient"
        _LOG.warning("Deno verification OS error (%s): %s", path, exc)
        ok = False
    except Exception as exc:
        _LOG.warning("Deno verification exception (%s): %s", path, exc)
        return "transient"
    with _DENO_VERIFY_LOCK:
        _DENO_OK_CACHE[key] = ok
    return "ok" if ok else "invalid"


def _ytdlp_supports_flag(ytdlp, flag):
    """Checks via `yt-dlp --help` (cached) whether yt-dlp supports a given CLI flag."""
    if not ytdlp or not _is_executable(ytdlp):
        return False
    try:
        st = os.stat(ytdlp)
        key = (os.path.abspath(ytdlp), st.st_mtime_ns, st.st_size)
    except OSError:
        return False
    with _YTDLP_FLAGS_LOCK:
        help_txt = _YTDLP_FLAGS_CACHE.get(key)
    if help_txt is None:
        try:
            env = _clean_system_env((ytdlp,), for_tool=ytdlp)
            with _YtdlpUse():
                r = _run_capture([ytdlp, "--help"], timeout=25, env=env)
            combined = (r.stdout or "") + "\n" + (r.stderr or "")
            if r.returncode == 0 and combined.strip():
                with _YTDLP_FLAGS_LOCK:
                    _YTDLP_FLAGS_CACHE[key] = combined
                help_txt = combined
            else:
                help_txt = combined
        except Exception as exc:
            _LOG.warning("Failed to inspect yt-dlp flags (%s): %s", ytdlp, exc)
            return False
    return flag in help_txt


def _ytdlp_deno_args(ytdlp, deno):
    """Builds explicit yt-dlp JS runtime / EJS flags for direct CLI invocations (downloads/metadata)."""
    if not deno:
        return []
    args = []
    if _ytdlp_supports_flag(ytdlp, "--js-runtimes"):
        args.extend(["--js-runtimes", f"deno:{os.path.abspath(deno)}"])
    if _ytdlp_supports_flag(ytdlp, "--remote-components"):
        args.extend(["--remote-components", "ejs:github"])
    return args


def find_deno(verify=True):
    exe_name = "deno.exe" if IS_WINDOWS else "deno"
    user_exe = os.path.join(_user_ytdlp_dir(create=False), exe_name)
    abs_user = os.path.abspath(user_exe)

    # Auto-recover if a previous update left a .old or 0-byte file
    deno_busy = is_deno_updating()
    if not deno_busy and not _is_executable(user_exe):
        old_exe = f"{user_exe}.old"
        if _is_executable(old_exe):
            try:
                _safe_replace(old_exe, user_exe)
                _LOG.info("Recovered app-managed deno binary from %s", old_exe)
            except Exception:
                pass

    candidates = [user_exe]
    for base in _app_base_dirs():
        candidates.extend([
            os.path.join(base, "bin", exe_name),
            os.path.join(base, exe_name),
        ])
    appdir = os.environ.get("APPDIR", "")
    if appdir:
        candidates.extend([
            os.path.join(appdir, "usr", "bin", exe_name),
            os.path.join(appdir, "bin", exe_name),
            os.path.join(appdir, exe_name),
        ])
    candidates.append(os.path.join(os.path.expanduser("~"), ".deno", "bin", exe_name))
    which_deno = shutil.which("deno")
    if which_deno:
        candidates.append(which_deno)
    for d in _common_tool_dirs():
        candidates.append(os.path.join(d, exe_name))

    seen = set()
    for cand in candidates:
        if not cand:
            continue
        try:
            abs_c = os.path.abspath(cand)
        except Exception:
            continue
        if abs_c in seen:
            continue
        seen.add(abs_c)
        if not _is_executable(abs_c):
            continue
        if not verify:
            return abs_c
        status = _verify_deno_status(abs_c)
        if status in ("ok", "transient"):
            return abs_c
        # Only remove app-managed copy when definitively incompatible (never on timeout/lock)
        if abs_c == abs_user and not deno_busy:
            try:
                os.remove(abs_c)
                _LOG.warning("Removed incompatible app-managed deno binary: %s", abs_c)
            except Exception:
                pass
    return None

def _is_self_updatable_deno(deno_path):
    """Allows `deno upgrade` only for app-managed, portable bundled, or official ~/.deno/bin binaries."""
    if not deno_path:
        return False
    try:
        abs_deno = os.path.abspath(deno_path)
        allowed_dirs = [
            os.path.abspath(_user_ytdlp_dir(create=False)),
            os.path.abspath(os.path.join(os.path.expanduser("~"), ".deno", "bin")),
        ]
        in_allowed = any(os.path.commonpath([abs_deno, d]) == d for d in allowed_dirs)
        if not (in_allowed or _is_bundled_tool_path(abs_deno) or _is_portable_app_bin_path(abs_deno)):
            return False
        deno_dir = os.path.dirname(abs_deno)
        return _is_dir_writable(deno_dir) and (IS_WINDOWS or os.access(abs_deno, os.W_OK))
    except Exception:
        return False


def _download_and_stage_deno(
    url,
    target_dir,
    exe_name,
    prefix=".deno_dl_",
    is_cancelled=None,
    expected_sha256=None,
    min_zip_bytes=1024 * 1024,
):
    """Downloads, SHA-256 verifies (fail-closed), extracts, and execution-checks a Deno binary into target_dir.

    Returns the staged executable temp path (registered via _register_temp) on success,
    or None if cancelled. Raises RuntimeError / requests.RequestException on failure.
    """
    norm_sha256 = (expected_sha256 or "").strip().lower()
    if not re.fullmatch(r"[0-9a-f]{64}", norm_sha256):
        raise RuntimeError("Missing or invalid expected SHA-256 digest for Deno archive (fail-closed)")

    zip_tmp = None
    exe_tmp = None
    succeeded = False
    try:
        fd, zip_tmp = tempfile.mkstemp(prefix=prefix, suffix=".zip", dir=target_dir)
        os.close(fd)
        _register_temp(zip_tmp)

        hasher = hashlib.sha256()
        with requests.get(
            url,
            stream=True,
            timeout=(15, 120),
            headers={"User-Agent": f"JKTFreePlayer/{__version__}"},
        ) as resp:
            resp.raise_for_status()
            with open(zip_tmp, "wb") as f_out:
                for chunk in resp.iter_content(chunk_size=131072):
                    if is_cancelled and is_cancelled():
                        return None
                    if chunk:
                        f_out.write(chunk)
                        hasher.update(chunk)

        if is_cancelled and is_cancelled():
            return None

        if os.path.getsize(zip_tmp) < min_zip_bytes:
            raise RuntimeError("Downloaded Deno archive is unexpectedly small")

        actual_sha = hasher.hexdigest().lower()
        if actual_sha != norm_sha256:
            raise RuntimeError(
                f"Deno archive SHA-256 mismatch (got {actual_sha[:16]}…, expected {norm_sha256[:16]}…)"
            )

        with zipfile.ZipFile(zip_tmp, "r") as zf:
            member = next(
                (n for n in zf.namelist() if os.path.basename(n).lower() == exe_name.lower()),
                None,
            )
            if not member:
                raise RuntimeError(f"{exe_name} not found inside Deno archive")

            fd2, exe_tmp = tempfile.mkstemp(
                prefix=".deno_stage_",
                suffix=".exe" if IS_WINDOWS else "",
                dir=target_dir,
            )
            os.close(fd2)
            _register_temp(exe_tmp)
            with zf.open(member, "r") as src_f, open(exe_tmp, "wb") as dst_f:
                shutil.copyfileobj(src_f, dst_f, length=131072)

        if not IS_WINDOWS:
            os.chmod(exe_tmp, os.stat(exe_tmp).st_mode | 0o755)

        if _verify_deno_status(exe_tmp) == "invalid":
            raise RuntimeError("Downloaded Deno binary cannot execute on this system")

        succeeded = True
        return exe_tmp
    finally:
        if zip_tmp:
            _unregister_temp(zip_tmp)
            try:
                if os.path.exists(zip_tmp):
                    os.remove(zip_tmp)
            except Exception:
                pass
        if not succeeded and exe_tmp:
            _unregister_temp(exe_tmp)
            try:
                if os.path.exists(exe_tmp):
                    os.remove(exe_tmp)
            except Exception:
                pass


def _deno_target_triple() -> str | None:
    """Returns the official Deno release target triple for the current OS and CPU architecture."""
    mach = (platform.machine() or "").strip().lower()
    if mach in ("amd64", "x86_64", "x64"):
        arch = "x86_64"
    elif mach in ("arm64", "aarch64"):
        arch = "aarch64"
    else:
        return None

    if IS_WINDOWS:
        return f"{arch}-pc-windows-msvc"
    if IS_MAC:
        return f"{arch}-apple-darwin"
    if IS_LINUX:
        return f"{arch}-unknown-linux-gnu"
    return None


def _deno_download_url(version: str | None = None) -> str | None:
    """Returns the official Deno release zip URL (pinned to `version` when supplied)."""
    target = _deno_target_triple()
    if not target:
        return None
    if version:
        tag = version if version.startswith("v") else f"v{version}"
        return f"https://github.com/denoland/deno/releases/download/{tag}/deno-{target}.zip"
    return f"https://github.com/denoland/deno/releases/latest/download/deno-{target}.zip"


def _fetch_deno_latest_version(timeout: int = 10) -> str | None:
    """Resolves the latest Deno release tag (e.g. '2.2.4') via lightweight GitHub redirect."""
    try:
        resp = requests.head(
            "https://github.com/denoland/deno/releases/latest",
            allow_redirects=True,
            timeout=timeout,
            headers={"User-Agent": f"JKTFreePlayer/{__version__}"},
        )
        m_tag = re.search(r"/tag/v?(\d+\.\d+\.\d+)", resp.url or "")
        if m_tag:
            return m_tag.group(1)
    except Exception as exc:
        _LOG.warning("Deno latest version lookup failed: %s", exc)
    return None


def _fetch_deno_sha256(version: str | None = None, timeout: int = 15) -> str | None:
    """Fetches the official SHA-256 digest for the current platform's Deno zip archive."""
    zip_url = _deno_download_url(version=version)
    if not zip_url:
        return None
    sha_url = f"{zip_url}.sha256sum"
    try:
        resp = requests.get(
            sha_url,
            timeout=timeout,
            headers={"User-Agent": f"JKTFreePlayer/{__version__}"},
        )
        if resp.status_code != 200:
            _LOG.warning("Deno checksum file unavailable (%s): HTTP %s", sha_url, resp.status_code)
            return None
        m = re.search(r"\b([0-9a-fA-F]{64})\b", resp.text or "")
        if m:
            return m.group(1).lower()
        _LOG.warning("Deno checksum file had unexpected format (%s)", sha_url)
    except Exception as exc:
        _LOG.warning("Deno SHA-256 lookup failed (%s): %s", sha_url, exc)
    return None


def get_deno_installed_at() -> float:
    """Returns epoch timestamp when Deno was auto-installed during this session (0.0 if not)."""
    return _deno_installed_at


def ensure_deno(status_cb=None, is_cancelled=None) -> str | None:
    """Returns the Deno executable path, downloading, SHA-256 verifying, and extracting it if missing."""
    global _deno_dl_failed_until, _deno_installed_at
    existing = find_deno()
    if existing:
        return existing
    if time.time() < _deno_dl_failed_until:
        return None
    if is_cancelled and is_cancelled():
        return None

    with _DENO_DL_LOCK:
        existing = find_deno()
        if existing:
            return existing
        if time.time() < _deno_dl_failed_until:
            return None
        if is_cancelled and is_cancelled():
            return None

        target = _deno_target_triple()
        if not target:
            _deno_dl_failed_until = time.time() + 3600
            return None

        exe_name = "deno.exe" if IS_WINDOWS else "deno"
        exe_tmp = None
        try:
            if status_cb:
                status_cb("⏳ Downloading Deno…")

            # Pin to exact release tag to prevent TOCTOU between checksum and zip download
            latest_ver = _fetch_deno_latest_version()
            url = _deno_download_url(version=latest_ver)
            if not url:
                _deno_dl_failed_until = time.time() + 3600
                return None
            expected_sha256 = _fetch_deno_sha256(version=latest_ver)
            if not expected_sha256:
                _deno_dl_failed_until = time.time() + 600
                _LOG.warning(
                    "Auto-download of Deno aborted (fail-closed): official SHA-256 checksum unavailable for %s",
                    latest_ver or "latest",
                )
                return None

            user_dir = _user_ytdlp_dir(create=True)
            user_exe = os.path.join(user_dir, exe_name)

            exe_tmp = _download_and_stage_deno(
                url,
                user_dir,
                exe_name,
                prefix=".deno_dl_",
                is_cancelled=is_cancelled,
                expected_sha256=expected_sha256,
            )
            if not exe_tmp:
                return None

            _safe_replace(exe_tmp, user_exe)
            _unregister_temp(exe_tmp)
            exe_tmp = None
            try:
                st = os.stat(user_exe)
                with _DENO_VERIFY_LOCK:
                    _DENO_OK_CACHE[(os.path.abspath(user_exe), st.st_mtime_ns, st.st_size)] = True
            except OSError:
                pass
            _deno_dl_failed_until = 0.0
            _deno_installed_at = time.time()
            _LOG.info(
                "Deno %s automatically installed to %s (sha256=%s)",
                latest_ver or "latest",
                user_exe,
                "verified" if expected_sha256 else "unavailable",
            )
            return user_exe
        except Exception as exc:
            _deno_dl_failed_until = time.time() + 600
            _LOG.warning("Auto-download of Deno failed: %s", exc)
            return None
        finally:
            if exe_tmp:
                _unregister_temp(exe_tmp)
                try:
                    if os.path.exists(exe_tmp):
                        os.remove(exe_tmp)
                except Exception:
                    pass


# ══════════════════════════════════════════════════════════════════════════════
# SRT Parsing, Cleaning & Subtitle Translation
# ══════════════════════════════════════════════════════════════════════════════

_SRT_TS_RE = re.compile(
    r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{1,2}):(\d{2}):(\d{2})[,.](\d{3})"
)
_SUB_HTML_TAG_RE = re.compile(r"<[^>]+>")


def _ts_to_ms(h, m, s, ms):
    return ((int(h) * 3600 + int(m) * 60 + int(s)) * 1000) + int(ms)


def _fmt_srt_ts(h, m, s, ms):
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(ms):03d}"


def _ms_to_srt_ts(total_ms):
    total_ms = max(0, int(total_ms))
    h, rem = divmod(total_ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _parse_and_clean_srt(srt_path):
    try:
        with open(srt_path, "r", encoding="utf-8-sig", errors="replace") as f:
            raw = f.read()
    except Exception:
        return []

    raw_cues = []
    for block in re.split(r"\r?\n\s*\r?\n", raw.strip()):
        lines = [l.strip() for l in block.splitlines() if l.strip()]
        if not lines:
            continue
        ts_idx = -1
        m = None
        for idx, line in enumerate(lines):
            m = _SRT_TS_RE.search(line)
            if m:
                ts_idx = idx
                break
        if ts_idx == -1 or m is None:
            continue

        start_ms = _ts_to_ms(m.group(1), m.group(2), m.group(3), m.group(4))
        end_ms   = _ts_to_ms(m.group(5), m.group(6), m.group(7), m.group(8))
        start_ts = _fmt_srt_ts(m.group(1), m.group(2), m.group(3), m.group(4))
        end_ts   = _fmt_srt_ts(m.group(5), m.group(6), m.group(7), m.group(8))

        text_lines = []
        for tl in lines[ts_idx + 1:]:
            cleaned = html.unescape(_SUB_HTML_TAG_RE.sub("", tl)).strip()
            if cleaned:
                text_lines.append(cleaned)
        if not text_lines:
            continue
        raw_cues.append({
            "start_ms": start_ms,
            "end_ms": end_ms,
            "start_ts": start_ts,
            "end_ts": end_ts,
            "lines": text_lines,
        })

    raw_cues.sort(key=lambda c: (c["start_ms"], c["end_ms"]))

    # Remove rolling duplicate lines (YouTube auto-captions)
    cleaned_cues = []
    for i, cue in enumerate(raw_cues):
        text_joined = " ".join(cue["lines"])
        if i + 1 < len(raw_cues):
            nxt_joined = " ".join(raw_cues[i + 1]["lines"])
            if (cue["end_ms"] - cue["start_ms"]) <= 80 and nxt_joined.startswith(text_joined):
                continue

        lines = list(cue["lines"])
        if cleaned_cues:
            prev = cleaned_cues[-1]
            # Merge cues with identical or near-identical start_ms (<=10ms) to avoid overlaps
            if abs(cue["start_ms"] - prev["start_ms"]) <= 10:
                merged_line = re.sub(r"\s+", " ", " ".join(lines)).strip()
                prev_txt = prev["text"]
                is_dup = (merged_line == prev_txt) or prev_txt.endswith(f" {merged_line}")
                if merged_line and not is_dup:
                    prev["text"] = f"{prev_txt} {merged_line}".strip()
                    prev["last_line"] = lines[-1]
                if cue["end_ms"] > prev["end_ms"]:
                    prev["end_ms"] = cue["end_ms"]
                    prev["end_ts"] = _ms_to_srt_ts(prev["end_ms"])
                continue
            if text_joined == prev["text"] and cue["start_ms"] <= prev["end_ms"] + 250:
                if cue["end_ms"] > prev["end_ms"]:
                    prev["end_ms"] = cue["end_ms"]
                    prev["end_ts"] = _ms_to_srt_ts(prev["end_ms"])
                continue
            if (
                len(lines) >= 2
                and prev["end_ms"] >= cue["start_ms"] - 120
                and lines[0] == prev["last_line"]
            ):
                lines = lines[1:]

        final_text = re.sub(r"\s+", " ", " ".join(lines)).strip()
        if not final_text:
            continue
        start_ms = cue["start_ms"]
        end_ms = max(start_ms + 1, cue["end_ms"])
        cleaned_cues.append({
            "start_ms": start_ms,
            "end_ms": end_ms,
            "start_ts": _ms_to_srt_ts(start_ms),
            "end_ts": _ms_to_srt_ts(end_ms),
            "text": final_text,
            "last_line": lines[-1],
        })

    # Prevent overlapping timestamps (required for MP4 mov_text in VLC/WMP)
    for i in range(len(cleaned_cues) - 1):
        cur = cleaned_cues[i]
        nxt = cleaned_cues[i + 1]
        if cur["end_ms"] > nxt["start_ms"]:
            cur["end_ms"] = max(cur["start_ms"] + 1, nxt["start_ms"])
            cur["end_ts"] = _ms_to_srt_ts(cur["end_ms"])
    return cleaned_cues


def _write_clean_srt(src_srt, dst_srt):
    """Cleans overlapping/duplicate cues from native SRT before muxing into MP4."""
    cues = _parse_and_clean_srt(src_srt)
    if not cues:
        return False
    blocks = [
        f"{idx + 1}\n{cue['start_ts']} --> {cue['end_ts']}\n{_wrap_sub_text(cue['text'])}"
        for idx, cue in enumerate(cues)
    ]
    with open(dst_srt, "w", encoding="utf-8") as f:
        f.write("\n\n".join(blocks) + "\n")
    return os.path.isfile(dst_srt) and os.path.getsize(dst_srt) > 0


def _wrap_sub_text(text, max_chars=44):
    text = re.sub(r"\s+", " ", (text or "")).strip()
    if len(text) <= max_chars or " " not in text:
        return text
    words = text.split(" ")
    mid = len(text) // 2
    best_i, best_diff = 1, len(text)
    cur_len = 0
    for i in range(1, len(words)):
        cur_len += len(words[i - 1]) + (1 if i > 1 else 0)
        diff = abs(cur_len - mid)
        if diff < best_diff:
            best_diff = diff
            best_i = i
    return " ".join(words[:best_i]) + "\n" + " ".join(words[best_i:])


def _parse_translated_chunk(translated, indexed_items):
    valid_ids = {idx for idx, _ in indexed_items}
    result = {}
    matches = [
        m for m in re.finditer(r"\[\s*\[\s*(\d+)\s*\]\s*\]", translated)
        if int(m.group(1)) in valid_ids
    ]
    if matches:
        for pos, m in enumerate(matches):
            idx = int(m.group(1))
            seg_start = m.end()
            seg_end = matches[pos + 1].start() if pos + 1 < len(matches) else len(translated)
            seg_txt = translated[seg_start:seg_end].strip()
            if seg_txt:
                result[idx] = seg_txt
    else:
        tlines = [l.strip() for l in translated.splitlines() if l.strip()]
        if len(tlines) == len(indexed_items):
            for (idx, _), tl in zip(indexed_items, tlines):
                result[idx] = tl
    return result


def _translate_chunk_clients5(session, indexed_items, target_lang="el", src_lang="auto"):
    payload = "\n".join(f"[[{idx}]] {txt}" for idx, txt in indexed_items)
    url = "https://clients5.google.com/translate_a/t"
    params = {"client": "dict-chrome-ex", "sl": src_lang, "tl": target_lang}
    r = session.post(url, params=params, data={"q": payload}, timeout=12)
    r.raise_for_status()
    data = r.json()
    if isinstance(data, list) and data:
        parts = []
        for item in data:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, list) and item and isinstance(item[0], str):
                parts.append(item[0])
        translated = "".join(parts)
    elif isinstance(data, str):
        translated = data
    else:
        return {}
    return _parse_translated_chunk(translated, indexed_items)


def _translate_chunk_gtx(session, indexed_items, target_lang="el", src_lang="auto"):
    payload = "\n".join(f"[[{idx}]] {txt}" for idx, txt in indexed_items)
    url = "https://translate.googleapis.com/translate_a/single"
    params = {"client": "gtx", "sl": src_lang, "tl": target_lang, "dt": "t"}
    r = session.post(url, params=params, data={"q": payload}, timeout=12)
    r.raise_for_status()
    data = r.json()
    if not isinstance(data, list) or not data or not isinstance(data[0], list):
        return {}
    translated = "".join(seg[0] for seg in data[0] if isinstance(seg, list) and seg and seg[0])
    return _parse_translated_chunk(translated, indexed_items)


def _translate_chunk_curl(_session, indexed_items, target_lang="el", src_lang="auto"):
    curl_bin = shutil.which("curl")
    if not curl_bin:
        raise RuntimeError("curl not found")
    payload = "\n".join(f"[[{idx}]] {txt}" for idx, txt in indexed_items)
    url = (
        "https://translate.googleapis.com/translate_a/single"
        f"?client=gtx&sl={quote(str(src_lang), safe='')}"
        f"&tl={quote(str(target_lang), safe='')}&dt=t"
    )
    cmd = [
        curl_bin, "-sS", "--fail", "--max-time", "12",
        "-A", "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "--data-urlencode", "q@-",
        url,
    ]
    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=_clean_system_env(),
        **_subprocess_kwargs(new_group=True),
    )
    _register_proc(proc)
    try:
        stdout, stderr = proc.communicate(input=payload, timeout=15)
    except subprocess.TimeoutExpired:
        _terminate_proc(proc)
        try:
            proc.communicate(timeout=2)
        except Exception:
            pass
        raise
    finally:
        _unregister_proc(proc)
    if proc.returncode != 0:
        raise RuntimeError(f"curl rc={proc.returncode}: {(stderr or '').strip()[:120]}")
    data = json.loads(stdout)
    if not isinstance(data, list) or not data or not isinstance(data[0], list):
        return {}
    translated = "".join(seg[0] for seg in data[0] if isinstance(seg, list) and seg and seg[0])
    return _parse_translated_chunk(translated, indexed_items)


def _translate_srt_file(src_srt, dst_srt, target_lang="el", src_lang="auto", is_cancelled=None, on_progress=None):
    cues = _parse_and_clean_srt(src_srt)
    if not cues:
        return False

    # Group into batches (~1350 characters / up to 24 cues per request)
    batches = []
    cur_batch, cur_len = [], 0
    for idx, cue in enumerate(cues):
        item_len = len(cue["text"]) + 10
        if cur_batch and (cur_len + item_len > 1350 or len(cur_batch) >= 24):
            batches.append(cur_batch)
            cur_batch, cur_len = [], 0
        cur_batch.append((idx, cue["text"]))
        cur_len += item_len
    if cur_batch:
        batches.append(cur_batch)

    translated_map = {}
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
    })
    providers = [
        ("clients5", _translate_chunk_clients5),
        ("gtx", _translate_chunk_gtx),
        ("curl", _translate_chunk_curl),
    ]
    try:
        total_batches = len(batches)
        for b_i, batch in enumerate(batches, 1):
            if is_cancelled and is_cancelled():
                return False
            chunk_res = {}
            for p_idx, (p_name, p_fn) in enumerate(list(providers)):
                if is_cancelled and is_cancelled():
                    return False
                try:
                    chunk_res = p_fn(session, batch, target_lang=target_lang, src_lang=src_lang)
                    if chunk_res:
                        if p_idx > 0:
                            providers.insert(0, providers.pop(p_idx))
                        break
                except Exception as exc:
                    _LOG.warning("Subtitle translate (%s) batch %d/%d failed: %s", p_name, b_i, total_batches, exc)
                    time.sleep(0.4)
            translated_map.update(chunk_res)
            if on_progress:
                on_progress(int(b_i * 100 / total_batches))
            if b_i < total_batches:
                time.sleep(0.2)
    finally:
        session.close()

    if is_cancelled and is_cancelled():
        return False
    # If less than 70% was translated, treat as failure to avoid embedding untranslated subtitles
    if len(translated_map) < max(1, math.ceil(len(cues) * 0.7)):
        _LOG.warning("Subtitle translation incomplete: %d/%d cues translated", len(translated_map), len(cues))
        return False

    out_blocks = []
    for idx, cue in enumerate(cues):
        tr_text = _wrap_sub_text(translated_map.get(idx, cue["text"]))
        out_blocks.append(f"{idx + 1}\n{cue['start_ts']} --> {cue['end_ts']}\n{tr_text}")

    with open(dst_srt, "w", encoding="utf-8") as f:
        f.write("\n\n".join(out_blocks) + "\n")
    return os.path.isfile(dst_srt) and os.path.getsize(dst_srt) > 0


# ══════════════════════════════════════════════════════════════════════════════
# URL Validation, Normalization & Channel Detection
# ══════════════════════════════════════════════════════════════════════════════

_KNOWN_MEDIA_HOSTS = (
    "youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com",
    "youtube-nocookie.com", "www.youtube-nocookie.com", "youtu.be",
    "vimeo.com", "www.vimeo.com",
    "dailymotion.com", "www.dailymotion.com", "dai.ly",
    "twitch.tv", "www.twitch.tv", "clips.twitch.tv",
    "soundcloud.com", "www.soundcloud.com", "m.soundcloud.com",
    "tiktok.com", "www.tiktok.com", "vm.tiktok.com",
    "facebook.com", "www.facebook.com", "fb.watch",
    "instagram.com", "www.instagram.com",
    "x.com", "twitter.com", "www.twitter.com",
    "rumble.com", "odysee.com", "bitchute.com", "peertube.tv",
)

_YT_CHANNEL_TAB_NAMES = {"videos", "shorts", "streams", "playlists", "featured", "live"}


def _normalize_channel_url(url):
    """Appends /videos to root YouTube channel URLs without false positives on handles like @olive."""
    raw = (url or "").strip()
    if not raw:
        return ""
    try:
        parsed = urlparse(raw)
    except Exception:
        return raw

    host = (parsed.hostname or "").lower()
    if not (host == "youtube.com" or host.endswith(".youtube.com")):
        return raw

    parts = [p for p in (parsed.path or "").split("/") if p]
    if not parts:
        return raw

    first_low = parts[0].lower()
    if first_low.startswith("@"):
        if len(parts) == 1:
            base = raw.split("?", 1)[0].split("#", 1)[0].rstrip("/")
            return base + "/videos"
        if len(parts) >= 2 and parts[-1].lower() in _YT_CHANNEL_TAB_NAMES:
            return raw
    elif first_low in ("channel", "c", "user"):
        if len(parts) == 2:
            base = raw.split("?", 1)[0].split("#", 1)[0].rstrip("/")
            return base + "/videos"
        if len(parts) >= 3 and parts[-1].lower() in _YT_CHANNEL_TAB_NAMES:
            return raw
    return raw


def _parse_search_target(query):
    """Determines whether the query is a direct URL (video or playlist/channel) or a search string.

    Returns a tuple (mode, target):
      - ("video", url)    -> single video (--no-playlist)
      - ("playlist", url) -> playlist or channel (--flat-playlist)
      - ("search", query) -> standard YouTube search (ytsearch)
    """
    raw = (query or "").strip()
    if not raw or any(ch.isspace() for ch in raw):
        return ("search", raw)

    low = raw.lower()
    url = None
    if low.startswith(("http://", "https://")):
        url = raw
    elif low.startswith("www."):
        url = "https://" + raw
    else:
        head = low.split("/", 1)[0].split("?", 1)[0]
        if head in _KNOWN_MEDIA_HOSTS and ("/" in raw or "?" in raw):
            url = "https://" + raw

    if not url:
        return ("search", raw)

    try:
        parsed = urlparse(url)
    except Exception:
        return ("search", raw)

    host = (parsed.hostname or "").lower()
    if not host or "." not in host:
        return ("search", raw)

    path = (parsed.path or "").strip("/")
    path_low = path.lower()
    qs = parse_qs(parsed.query)

    is_yt = (
        host == "youtu.be"
        or host.endswith(".youtu.be")
        or host == "youtube.com"
        or host.endswith(".youtube.com")
        or host == "youtube-nocookie.com"
        or host.endswith(".youtube-nocookie.com")
    )

    if is_yt:
        if host == "youtu.be" or host.endswith(".youtu.be"):
            return ("video", url) if path else ("search", raw)
        if path_low == "watch" and "v" in qs:
            return ("video", url)
        if path_low.startswith(("shorts/", "live/", "embed/", "v/")):
            return ("video", url)
        if path_low == "playlist" or ("list" in qs and "v" not in qs):
            return ("playlist", url)
        if path_low.startswith(("@", "channel/", "c/", "user/")):
            return ("playlist", _normalize_channel_url(url))
        if path_low.endswith(("/videos", "/shorts", "/streams", "/playlists")):
            return ("playlist", url)
        return ("video", url)

    if any(seg in f"/{path_low}/" for seg in ("/playlist/", "/playlists/", "/sets/", "/channel/")):
        return ("playlist", url)
    return ("video", url)


def _resolve_video_url(video):
    """Returns the actual URL of a video (YouTube or any yt-dlp supported platform)."""
    for key in ("webpage_url", "original_url", "url"):
        u = (video.get(key) or "").strip()
        if u.startswith(("http://", "https://")):
            return u
    vid = (video.get("id") or "").strip()
    return f"https://www.youtube.com/watch?v={vid}" if vid else ""


def _resolve_thumb_url(video, video_url=""):
    """Returns the best available thumbnail URL for YouTube and non-YouTube videos."""
    vid = (video.get("id") or "").strip()
    extractor = (video.get("extractor") or video.get("ie_key") or "").lower()
    is_yt = ("youtube" in extractor) or ("youtube.com" in video_url) or ("youtu.be" in video_url)
    if is_yt and vid and len(vid) == 11:
        return f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
    thumb = (video.get("thumbnail") or "").strip()
    if thumb.startswith(("http://", "https://")):
        return thumb
    thumbs = video.get("thumbnails")
    if isinstance(thumbs, list):
        for item in reversed(thumbs):
            if isinstance(item, dict):
                u = (item.get("url") or "").strip()
                if u.startswith(("http://", "https://")):
                    return u
    if vid and len(vid) == 11:
        return f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
    return ""


def _extract_videos_from_json_lines(stdout):
    """Extracts a clean video list from yt-dlp NDJSON output (recursive flattening + filtering)."""
    raw_items = []

    def _collect(obj):
        if not isinstance(obj, dict):
            return
        if obj.get("_type") == "playlist" and isinstance(obj.get("entries"), list):
            for entry in obj["entries"]:
                _collect(entry)
        else:
            raw_items.append(obj)

    for line in (stdout or "").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            _collect(json.loads(line))
        except Exception:
            continue

    videos = []
    for v in raw_items:
        if (v.get("ie_key") or "").lower() == "youtubetab":
            continue
        if v.get("_type") == "playlist":
            continue
        title = (v.get("title") or "").strip()
        if title.lower() in _UNAVAILABLE_TITLES:
            continue
        if not _resolve_video_url(v):
            continue
        videos.append(v)
    return videos


# ══════════════════════════════════════════════════════════════════════════════
# Pillow Obsidian Glass Procedural Renderer
# ══════════════════════════════════════════════════════════════════════════════

_PIL_RESAMPLING = getattr(Image, "Resampling", Image)
LANCZOS_FILTER  = _PIL_RESAMPLING.LANCZOS
BILINEAR_FILTER = _PIL_RESAMPLING.BILINEAR


def _hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _lerp_rgb(c1, c2, t):
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def _rgb_to_hex(rgb):
    return "#{:02x}{:02x}{:02x}".format(*rgb)


def _pick_ui_font(root):
    """Selects the cleanest modern UI font for the current operating system."""
    try:
        available = set(tkfont.families(root))
    except Exception:
        available = set()
    if IS_WINDOWS:
        candidates = ["Segoe UI", "Calibri", "Arial"]
    elif IS_MAC:
        candidates = ["SF Pro Display", "Helvetica Neue", "Helvetica"]
    else:
        candidates = ["Inter", "Ubuntu", "Noto Sans", "Cantarell", "DejaVu Sans", "Arial"]
    for c in candidates:
        if c in available:
            return c
    return "Arial"


# ── Pillow Glassmorphic Graphics Engine ──────────────────────────────────────

class GlassRenderer:
    """Generates and caches (LRU) anti-aliased glass gradients & UI assets."""

    def __init__(self, cache_limit=500):
        self._cache = OrderedDict()
        self._bar_cache = OrderedDict()
        self._limit = cache_limit

    def _get_cached(self, key):
        if key in self._cache:
            self._cache.move_to_end(key)
            return self._cache[key]
        return None

    def _put_cached(self, key, photo):
        self._cache[key] = photo
        if len(self._cache) > self._limit:
            self._cache.popitem(last=False)
        return photo

    @staticmethod
    def _vgrad_rgba(w, h, top_hex, bot_hex, alpha=255):
        w, h = max(1, int(w)), max(1, int(h))
        c1 = _hex_to_rgb(top_hex)
        c2 = _hex_to_rgb(bot_hex)
        strip = Image.new("RGBA", (1, h))
        denom = max(1, h - 1)
        px = strip.load()
        for y in range(h):
            r, g, b = _lerp_rgb(c1, c2, y / denom)
            px[0, y] = (r, g, b, alpha)
        return strip.resize((w, h), BILINEAR_FILTER)

    @staticmethod
    def _vgrad_slice_rgb(w, h, bar_top_hex, bar_bot_hex, bar_h, y_off):
        """Crops the exact bar gradient slice so rounded corners blend seamlessly."""
        w, h = max(1, int(w)), max(1, int(h))
        bar_h = max(h, int(bar_h))
        c1 = _hex_to_rgb(bar_top_hex)
        c2 = _hex_to_rgb(bar_bot_hex)
        strip = Image.new("RGBA", (1, h))
        denom = max(1, bar_h - 1)
        px = strip.load()
        for y in range(h):
            t = max(0.0, min(1.0, (y_off + y) / denom))
            r, g, b = _lerp_rgb(c1, c2, t)
            px[0, y] = (r, g, b, 255)
        return strip.resize((w, h), BILINEAR_FILTER)

    @staticmethod
    def _rounded_mask(w, h, radius):
        mask = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(mask)
        r = max(0, min(radius, w // 2, h // 2))
        if hasattr(d, "rounded_rectangle"):
            d.rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
        else:
            d.rectangle([r, 0, w - r, h], fill=255)
            d.rectangle([0, r, w, h - r], fill=255)
            d.pieslice([0, 0, r * 2, r * 2], 180, 270, fill=255)
            d.pieslice([w - r * 2, 0, w, r * 2], 270, 360, fill=255)
            d.pieslice([0, h - r * 2, r * 2, h], 90, 180, fill=255)
            d.pieslice([w - r * 2, h - r * 2, w, h], 0, 90, fill=255)
        return mask

    @classmethod
    def _apply_glass_sheen(cls, img_rgba, intensity=22):
        """Adds a glass highlight sheen across the top ~46% of the surface."""
        if intensity <= 0:
            return img_rgba
        w, h = img_rgba.size
        sheen_h = max(2, int(h * 0.46))
        strip = Image.new("RGBA", (1, h), (255, 255, 255, 0))
        px = strip.load()
        for y in range(sheen_h):
            t = 1.0 - (y / max(1, sheen_h - 1))
            a = int(intensity * (t ** 1.35))
            px[0, y] = (255, 255, 255, a)
        sheen = strip.resize((w, h), BILINEAR_FILTER)
        return Image.alpha_composite(img_rgba, sheen)

    def bar_bg(self, w, h, top_hex, bot_hex, top_line=None, bot_line=None, glow=False):
        w, h = max(4, int(w)), max(4, int(h))
        key = ("bar", w, h, top_hex, bot_hex, top_line, bot_line, glow)
        if key in self._bar_cache:
            self._bar_cache.move_to_end(key)
            return self._bar_cache[key]

        img = self._vgrad_rgba(w, h, top_hex, bot_hex)
        img = self._apply_glass_sheen(img, intensity=12)

        if glow:
            g_strip = Image.new("RGBA", (w, 1), (0, 0, 0, 0))
            gpx = g_strip.load()
            cx = w * 0.48
            span = max(120.0, w * 0.38)
            for x in range(w):
                dist = abs(x - cx) / span
                if dist < 1.0:
                    a = int(16 * ((1.0 - dist) ** 2))
                    gpx[x, 0] = (126, 242, 227, a)
            glow_img = g_strip.resize((w, h), BILINEAR_FILTER)
            img = Image.alpha_composite(img, glow_img)

        d = ImageDraw.Draw(img)
        if top_line:
            d.line([(0, 0), (w - 1, 0)], fill=_hex_to_rgb(top_line) + (255,))
        if bot_line:
            d.line([(0, h - 1), (w - 1, h - 1)], fill=_hex_to_rgb(bot_line) + (255,))

        photo = ImageTk.PhotoImage(img.convert("RGB"))
        self._bar_cache[key] = photo
        if len(self._bar_cache) > 8:
            self._bar_cache.popitem(last=False)
        return photo

    def glass_panel(self, w, h, top_hex, bot_hex, bdr_top_hex, bdr_bot_hex,
                    radius=10, gloss=20, bg_hex=None, backdrop_grad=None,
                    shadow=False, rgba_out=False):
        """Creates a rounded glass panel with 2x anti-aliasing and a specular rim."""
        w, h = max(6, int(w)), max(6, int(h))
        key = (
            "panel", w, h, top_hex, bot_hex, bdr_top_hex, bdr_bot_hex,
            radius, gloss, bg_hex, backdrop_grad, shadow, rgba_out,
        )
        cached = self._get_cached(key)
        if cached:
            return cached

        ss = 2
        W, H = w * ss, h * ss
        R = max(0, min(radius * ss, W // 2, H // 2))

        if backdrop_grad is not None:
            b_top, b_bot, bar_h, y_off = backdrop_grad
            base = self._vgrad_slice_rgb(W, H, b_top, b_bot, bar_h * ss, y_off * ss)
        elif rgba_out:
            base = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        else:
            bg_rgb = _hex_to_rgb(bg_hex or BG_CANVAS)
            base = Image.new("RGBA", (W, H), bg_rgb + (255,))

        pad_b = 4 if shadow else 0
        box_h = H - pad_b

        if shadow:
            sh_mask = self._rounded_mask(W, box_h, R)
            sh_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            sh_solid = Image.new("RGBA", (W, box_h), (0, 0, 0, 95))
            sh_layer.paste(sh_solid, (0, pad_b), sh_mask)
            base = Image.alpha_composite(base, sh_layer)

        outer_mask = self._rounded_mask(W, box_h, R)
        bdr_img = self._vgrad_rgba(W, box_h, bdr_top_hex, bdr_bot_hex)
        bdr_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bdr_layer.paste(bdr_img, (0, 0), outer_mask)
        base = Image.alpha_composite(base, bdr_layer)

        bw = ss  # 1px final border
        iw, ih = max(2, W - 2 * bw), max(2, box_h - 2 * bw)
        inner_mask = self._rounded_mask(iw, ih, max(0, R - bw))
        body = self._vgrad_rgba(iw, ih, top_hex, bot_hex)
        body = self._apply_glass_sheen(body, intensity=gloss)

        bd = ImageDraw.Draw(body)
        bd.line([(max(2, R // 2), 0), (max(2, iw - R // 2), 0)], fill=(255, 255, 255, 38))

        body_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        body_layer.paste(body, (bw, bw), inner_mask)
        base = Image.alpha_composite(base, body_layer)

        final = base.resize((w, h), LANCZOS_FILTER)
        if not rgba_out:
            final = final.convert("RGB")
        photo = ImageTk.PhotoImage(final)
        return self._put_cached(key, photo)

    def duration_pill(self, w, h):
        w, h = max(16, int(w)), max(14, int(h))
        key = ("durpill", w, h)
        cached = self._get_cached(key)
        if cached:
            return cached

        ss = 2
        W, H = w * ss, h * ss
        R = min(H // 2, 10)
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        mask = self._rounded_mask(W, H, R)
        fill = Image.new("RGBA", (W, H), (8, 10, 14, 210))
        img.paste(fill, (0, 0), mask)

        d = ImageDraw.Draw(img)
        if hasattr(d, "rounded_rectangle"):
            d.rounded_rectangle([1, 1, W - 2, H - 2], radius=max(2, R - 1),
                                outline=(255, 255, 255, 58), width=2)

        photo = ImageTk.PhotoImage(img.resize((w, h), LANCZOS_FILTER))
        return self._put_cached(key, photo)

    def play_overlay(self, size=48):
        key = ("play_overlay", size)
        cached = self._get_cached(key)
        if cached:
            return cached

        ss = 3
        S = size * ss
        img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)

        d.ellipse([2, 2, S - 3, S - 3], fill=(10, 14, 20, 175),
                  outline=(126, 242, 227, 220), width=ss + 1)
        d.chord([6, 6, S - 7, S - 7], 195, 345, fill=(255, 255, 255, 34))

        cx, cy = S * 0.53, S * 0.50
        r = S * 0.19
        pts = [
            (cx - r * 0.72, cy - r * 0.95),
            (cx - r * 0.72, cy + r * 0.95),
            (cx + r * 1.05, cy),
        ]
        d.polygon(pts, fill=(242, 252, 250, 245))

        photo = ImageTk.PhotoImage(img.resize((size, size), LANCZOS_FILTER))
        return self._put_cached(key, photo)

    def welcome_glow(self, w, h):
        w, h = max(40, int(w)), max(40, int(h))
        key = ("welcome", w, h)
        cached = self._get_cached(key)
        if cached:
            return cached

        img = self._vgrad_rgba(w, h, "#171c26", "#10131a")
        img = self._apply_glass_sheen(img, intensity=16)

        ss = 2
        W, H = w * ss, h * ss
        base = Image.new("RGBA", (W, H), _hex_to_rgb(BG_CANVAS) + (255,))
        outer_m = self._rounded_mask(W, H, 36)
        bdr = self._vgrad_rgba(W, H, "#3e495e", "#1d222e")
        bl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bl.paste(bdr, (0, 0), outer_m)
        base = Image.alpha_composite(base, bl)

        inner_m = self._rounded_mask(W - 4, H - 4, 34)
        body = img.resize((W - 4, H - 4), BILINEAR_FILTER)
        il = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        il.paste(body, (2, 2), inner_m)
        base = Image.alpha_composite(base, il)

        photo = ImageTk.PhotoImage(base.resize((w, h), LANCZOS_FILTER).convert("RGB"))
        return self._put_cached(key, photo)

    def folder_icon(self, width=22, height=18, state="normal"):
        """Generates an anti-aliased glass folder icon matching the Obsidian Glass theme."""
        width, height = max(12, int(width)), max(10, int(height))
        key = ("folder_icon", width, height, state)
        cached = self._get_cached(key)
        if cached:
            return cached

        ss = 4
        W, H = width * ss, height * ss
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))

        palettes = {
            "normal": {
                "back":     "#1e2534",
                "back_bdr": "#4d5d78",
                "top":      "#303b50",
                "bot":      "#1a212e",
                "bdr":      "#5a6e8c",
                "hi":       (126, 242, 227, 88),
                "gloss":    24,
            },
            "hover": {
                "back":     "#20313d",
                "back_bdr": "#5daea6",
                "top":      "#344b5c",
                "bot":      "#1e2d3a",
                "bdr":      "#75d6cb",
                "hi":       (126, 242, 227, 135),
                "gloss":    30,
            },
            "selected": {
                "back":     "#1b3b42",
                "back_bdr": "#7ef2e3",
                "top":      "#2e6068",
                "bot":      "#19373f",
                "bdr":      "#7ef2e3",
                "hi":       (199, 255, 248, 170),
                "gloss":    38,
            },
            "muted": {
                "back":     "#151922",
                "back_bdr": "#2b3242",
                "top":      "#202633",
                "bot":      "#141821",
                "bdr":      "#363f52",
                "hi":       (126, 242, 227, 36),
                "gloss":    12,
            },
        }
        p = palettes.get(state, palettes["normal"])

        # ── Back body + folder tab ──────────────────────────────────────────
        tab_x0  = int(W * 0.08)
        tab_y0  = int(H * 0.08)
        tab_x1  = int(W * 0.42)
        tab_x2  = int(W * 0.52)
        body_y0 = int(H * 0.24)
        body_x1 = int(W * 0.92)
        body_y1 = int(H * 0.88)
        r_tab   = max(2, int(ss * 1.4))
        r_back  = max(2, int(ss * 2.0))

        back_mask = Image.new("L", (W, H), 0)
        bmd = ImageDraw.Draw(back_mask)
        if hasattr(bmd, "rounded_rectangle"):
            bmd.rounded_rectangle([tab_x0, body_y0, body_x1, body_y1], radius=r_back, fill=255)
            bmd.rounded_rectangle([tab_x0, tab_y0, tab_x1, body_y0 + r_back], radius=r_tab, fill=255)
        else:
            bmd.rectangle([tab_x0, body_y0, body_x1, body_y1], fill=255)
            bmd.rectangle([tab_x0, tab_y0, tab_x1, body_y0 + r_back], fill=255)
        bmd.polygon([
            (tab_x1 - r_tab, tab_y0),
            (tab_x2, body_y0),
            (tab_x1 - r_tab, body_y0 + 2),
        ], fill=255)

        back_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        back_fill = Image.new("RGBA", (W, H), _hex_to_rgb(p["back"]) + (255,))
        back_layer.paste(back_fill, (0, 0), back_mask)

        bd = ImageDraw.Draw(back_layer)
        lw = max(1, ss // 2)
        bd.line(
            [(tab_x0 + r_tab, tab_y0 + lw), (tab_x1 - r_tab // 2, tab_y0 + lw)],
            fill=_hex_to_rgb(p["back_bdr"]) + (235,), width=lw,
        )
        bd.line(
            [
                (tab_x1 - r_tab // 2, tab_y0 + lw),
                (tab_x2, body_y0 + lw),
                (body_x1 - r_back, body_y0 + lw),
            ],
            fill=_hex_to_rgb(p["back_bdr"]) + (215,), width=lw,
        )
        img = Image.alpha_composite(img, back_layer)

        # ── Front glass folder face with gradient & sheen ───────────────────
        fx0 = int(W * 0.06)
        fy0 = int(H * 0.30)
        fx1 = int(W * 0.94)
        fy1 = int(H * 0.91)
        fw = max(2, fx1 - fx0)
        fh = max(2, fy1 - fy0)
        r_front = max(2, int(ss * 2.1))

        front_grad = self._vgrad_rgba(fw, fh, p["top"], p["bot"])
        front_grad = self._apply_glass_sheen(front_grad, intensity=p["gloss"])
        fmask = self._rounded_mask(fw, fh, r_front)

        front_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        front_layer.paste(front_grad, (fx0, fy0), fmask)

        fd = ImageDraw.Draw(front_layer)
        fd.line(
            [(fx0 + r_front, fy0 + ss), (fx1 - r_front, fy0 + ss)],
            fill=p["hi"], width=lw,
        )
        if hasattr(fd, "rounded_rectangle"):
            fd.rounded_rectangle(
                [fx0, fy0, fx1, fy1], radius=r_front,
                outline=_hex_to_rgb(p["bdr"]) + (245,), width=max(1, ss // 2 + 1),
            )
        else:
            fd.rectangle(
                [fx0, fy0, fx1, fy1],
                outline=_hex_to_rgb(p["bdr"]) + (245,), width=max(1, ss // 2 + 1),
            )
        img = Image.alpha_composite(img, front_layer)

        photo = ImageTk.PhotoImage(img.resize((width, height), LANCZOS_FILTER))
        return self._put_cached(key, photo)

    @classmethod
    def process_thumbnail(cls, pil_img, tw, th, radius=9):
        """Auto-crops 4:3 letterbox to 16:9, rounds corners, and adds a subtle vignette."""
        src = pil_img.convert("RGBA")
        sw, sh = src.size
        target_ratio = tw / max(1, th)
        src_ratio = sw / max(1, sh)

        if abs(src_ratio - target_ratio) > 0.05:
            if src_ratio < target_ratio:
                new_h = max(1, int(sw / target_ratio))
                top = (sh - new_h) // 2
                src = src.crop((0, top, sw, top + new_h))
            else:
                new_w = max(1, int(sh * target_ratio))
                left = (sw - new_w) // 2
                src = src.crop((left, 0, left + new_w, sh))

        resized = src.resize((tw, th), LANCZOS_FILTER)

        vig_h = max(18, int(th * 0.30))
        vstrip = Image.new("RGBA", (1, th), (0, 0, 0, 0))
        vpx = vstrip.load()
        start_y = th - vig_h
        for y in range(start_y, th):
            t = (y - start_y) / max(1, vig_h - 1)
            vpx[0, y] = (6, 8, 12, int(140 * (t ** 1.4)))
        resized = Image.alpha_composite(resized, vstrip.resize((tw, th), BILINEAR_FILTER))

        d = ImageDraw.Draw(resized)
        if hasattr(d, "rounded_rectangle"):
            d.rounded_rectangle([0, 0, tw - 1, th - 1], radius=radius,
                                outline=(255, 255, 255, 36), width=1)

        mask_2x = cls._rounded_mask(tw * 2, th * 2, radius * 2)
        mask = mask_2x.resize((tw, th), LANCZOS_FILTER)

        out = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        out.paste(resized, (0, 0), mask)
        return out


# ══════════════════════════════════════════════════════════════════════════════
# Tooltips & Rich Info Overlays
# ══════════════════════════════════════════════════════════════════════════════

def _safe_pointer_xy(widget):
    """Returns (px, py) or (None, None) when Tk/Wayland reports the off-screen sentinel (-1, -1)."""
    try:
        px = widget.winfo_pointerx()
        py = widget.winfo_pointery()
        if px == -1 and py == -1:
            return None, None
        return px, py
    except Exception:
        return None, None


def _make_glass_popup_shell(parent):
    """Creates a hidden dark-glass Toplevel shell (preventing corner flash)."""
    win = tk.Toplevel(parent)
    win.withdraw()
    if IS_LINUX:
        try:
            win.transient(parent.winfo_toplevel())
        except Exception:
            pass
    win.wm_overrideredirect(True)
    try:
        win.attributes("-topmost", True)
    except Exception:
        pass
    win.configure(bg="#050608")

    outer = tk.Frame(win, bg="#050608", padx=1, pady=1)
    outer.pack()
    rim = tk.Frame(outer, bg=CLR_POPUP_BDR, padx=1, pady=1)
    rim.pack()
    body = tk.Frame(rim, bg=CLR_POPUP_BG)
    body.pack()
    return win, body


def _clamp_popup_xy(ref_widget, x, y, pw, ph):
    """Clamps popup coordinates without pushing it off secondary monitors or Wayland."""
    try:
        top = ref_widget.winfo_toplevel()
        vx = top.winfo_vrootx()
        vy = top.winfo_vrooty()
        vw = max(top.winfo_screenwidth(), top.winfo_vrootwidth())
        vh = max(top.winfo_screenheight(), top.winfo_vrootheight())
        rx = top.winfo_rootx()
        ry = top.winfo_rooty()
        rw = max(1, top.winfo_width())
        rh = max(1, top.winfo_height())

        # If the window is on a secondary monitor (outside primary bounds),
        # allow virtual bounds covering at least the window itself.
        min_x = min(vx, rx)
        max_x = max(min_x, max(vx + vw, rx + rw) - pw)
        min_y = min(vy, ry)
        max_y = max(min_y, max(vy + vh, ry + rh) - ph)
        cx = max(min_x, min(int(x), max_x))
        cy = max(min_y, min(int(y), max_y))
        return cx, cy
    except Exception:
        return int(x), int(y)


def _present_glass_popup(win, x, y):
    """Positions and shows the popup cleanly at its final coordinates without corner flash."""
    win.wm_geometry(f"+{int(x)}+{int(y)}")
    win.deiconify()
    try:
        win.lift()
    except Exception:
        pass


def _pointer_in_tooltip_zone(widget, tip_win, pad=6):
    """Checks whether the pointer is over the widget, the tooltip, or the bridge between them."""
    try:
        if not widget or not widget.winfo_exists():
            return False
        px, py = _safe_pointer_xy(widget)
        if px is None:
            return False

        wx = widget.winfo_rootx()
        wy = widget.winfo_rooty()
        ww = max(widget.winfo_width(), widget.winfo_reqwidth())
        wh = max(widget.winfo_height(), widget.winfo_reqheight())

        if (wx - pad) <= px <= (wx + ww + pad) and (wy - pad) <= py <= (wy + wh + pad):
            return True

        if tip_win and tip_win.winfo_exists():
            tx = tip_win.winfo_rootx()
            ty = tip_win.winfo_rooty()
            tw = max(tip_win.winfo_width(), tip_win.winfo_reqwidth())
            th = max(tip_win.winfo_height(), tip_win.winfo_reqheight())

            if (tx - pad) <= px <= (tx + tw + pad) and (ty - pad) <= py <= (ty + th + pad):
                return True

            bx1 = min(wx, tx) - pad
            bx2 = max(wx + ww, tx + tw) + pad
            if ty + th <= wy:
                by1, by2 = ty + th - pad, wy + pad
            elif wy + wh <= ty:
                by1, by2 = wy + wh - pad, ty + pad
            else:
                by1 = min(wy, ty) - pad
                by2 = max(wy + wh, ty + th) + pad

            if bx1 <= px <= bx2 and by1 <= py <= by2:
                return True
    except Exception:
        pass
    return False


class SimpleTooltip:
    """Lightweight glass tooltip for toolbar buttons."""

    def __init__(self, widget, text_fn, app):
        self.widget   = widget
        self._text_fn = text_fn
        self.app      = app
        self._tip_win = None
        self._show_id = None

        widget.bind("<Enter>",   self._on_enter,   add="+")
        widget.bind("<Leave>",   self._on_leave,   add="+")
        widget.bind("<Destroy>", self._on_destroy, add="+")

    def _on_enter(self, _e=None):
        if self.app._closing:
            return
        self._cancel()
        self._show_id = self.widget.after(360, self._show)

    def _on_leave(self, _e=None):
        self._hide_win()

    def _on_destroy(self, _e=None):
        self._hide_win()

    def _cancel(self):
        if self._show_id:
            try:
                self.widget.after_cancel(self._show_id)
            except Exception:
                pass
            self._show_id = None

    def _show(self):
        self._hide_win()
        if self.app._closing or not self.widget.winfo_exists():
            return
        txt = self._text_fn() if callable(self._text_fn) else str(self._text_fn)
        if not txt:
            return
        tip, body = _make_glass_popup_shell(self.widget)
        tk.Label(
            body, text=txt, bg=CLR_POPUP_BG, fg=CLR_TEXT,
            font=(self.app.ui_font, 8), padx=10, pady=5, anchor="w",
        ).pack()
        tip.update_idletasks()
        tw, th = tip.winfo_reqwidth(), tip.winfo_reqheight()
        x = self.widget.winfo_rootx()
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 6
        x, y = _clamp_popup_xy(self.widget, x, y, tw, th)
        _present_glass_popup(tip, x, y)
        self._tip_win = tip

    def _hide_win(self):
        self._cancel()
        if self._tip_win:
            try:
                self._tip_win.destroy()
            except Exception:
                pass
            self._tip_win = None


class URLTooltip:
    """Glass tooltip bubble above 🔗 — clicking the bubble or 🔗 copies the URL."""

    GRACE_SEC = 0.38

    def __init__(self, widget, url, app):
        self.widget       = widget
        self.url          = url
        self.app          = app
        self._tip_win     = None
        self._lbl         = None
        self._show_id     = None
        self._poll_id     = None
        self._hide_id     = None
        self._leave_since = None
        self._copied_lock = False

        widget.bind("<Enter>",   self._on_widget_enter, add="+")
        widget.bind("<Leave>",   self._on_widget_leave, add="+")
        widget.bind("<Destroy>", lambda _e: self._hide_win(), add="+")

    def _cancel_show(self):
        if self._show_id:
            try:
                self.widget.after_cancel(self._show_id)
            except Exception:
                pass
            self._show_id = None

    def _cancel_poll(self):
        if self._poll_id:
            try:
                self.widget.after_cancel(self._poll_id)
            except Exception:
                pass
            self._poll_id = None

    def _cancel_hide(self):
        if self._hide_id:
            try:
                self.widget.after_cancel(self._hide_id)
            except Exception:
                pass
            self._hide_id = None

    def _on_widget_enter(self, _e=None):
        if self.app._closing:
            return
        self._leave_since = None
        if self._tip_win and self._tip_win.winfo_exists():
            return
        self._cancel_show()
        self._show_id = self.widget.after(260, self._show)

    def _on_widget_leave(self, _e=None):
        self._cancel_show()

    def _start_poll(self):
        self._cancel_poll()
        self._leave_since = None
        if not self.app._closing:
            self._poll_id = self.widget.after(80, self._poll)

    def _poll(self):
        if self.app._closing or not self._tip_win or not self._tip_win.winfo_exists() or not self.widget.winfo_exists():
            self._poll_id = None
            if self._tip_win:
                self._hide_win()
            return
        if self._copied_lock:
            self._poll_id = self.widget.after(120, self._poll)
            return
        if _pointer_in_tooltip_zone(self.widget, self._tip_win, pad=6):
            self._leave_since = None
            self._poll_id = self.widget.after(80, self._poll)
        else:
            now = time.monotonic()
            if self._leave_since is None:
                self._leave_since = now
            if now - self._leave_since >= self.GRACE_SEC:
                self._poll_id = None
                self._hide_win()
            else:
                self._poll_id = self.widget.after(80, self._poll)

    def _do_copy(self, _e=None):
        if self.app._closing:
            return
        try:
            self.app._copy_to_clipboard(self.url)
            self._copied_lock = True
            self._cancel_hide()
            if self._lbl and self._lbl.winfo_exists():
                self._lbl.config(text="✓  Copied!", fg=CLR_GOLD, bg="#192926")
                if self._tip_win and self._tip_win.winfo_exists():
                    self._tip_win.update_idletasks()
                    tw = self._tip_win.winfo_reqwidth()
                    th = self._tip_win.winfo_reqheight()
                    wx, wy = self.widget.winfo_rootx(), self.widget.winfo_rooty()
                    ww = max(self.widget.winfo_width(), self.widget.winfo_reqwidth())
                    x, y = _clamp_popup_xy(self.widget, wx + ww // 2 - tw // 2, wy - th - 2, tw, th)
                    self._tip_win.wm_geometry(f"+{x}+{y}")
            self._hide_id = self.widget.after(1100, self._hide_win)
        except Exception:
            pass

    def copy_now(self):
        """Copies directly when the 🔗 button itself is clicked."""
        if self.app._closing:
            return
        self._cancel_show()
        if not self._tip_win or not self._tip_win.winfo_exists():
            self._show()
        self._do_copy()

    def _show(self):
        self._hide_win()
        if self.app._closing or not self.widget.winfo_exists():
            return

        tip, body = _make_glass_popup_shell(self.widget)
        lbl = tk.Label(
            body,
            text="🔗  Copy URL",
            bg=CLR_POPUP_BG,
            fg=CLR_ACCENT,
            font=(self.app.ui_font, 9, "bold"),
            padx=12, pady=7,
            cursor="hand2",
        )
        lbl.pack()

        tip.update_idletasks()
        tw, th = tip.winfo_reqwidth(), tip.winfo_reqheight()
        wx, wy = self.widget.winfo_rootx(), self.widget.winfo_rooty()
        ww = max(self.widget.winfo_width(), self.widget.winfo_reqwidth())
        x, y = _clamp_popup_xy(self.widget, wx + ww // 2 - tw // 2, wy - th - 2, tw, th)
        _present_glass_popup(tip, x, y)

        def _on_lbl_enter(_e=None):
            self._leave_since = None
            if not self._copied_lock and lbl.winfo_exists():
                lbl.config(bg=CLR_POPUP_HOVER)

        def _on_lbl_leave(_e=None):
            if not self._copied_lock and lbl.winfo_exists():
                lbl.config(bg=CLR_POPUP_BG)

        lbl.bind("<Enter>", _on_lbl_enter)
        lbl.bind("<Leave>", _on_lbl_leave)
        lbl.bind("<Button-1>", self._do_copy)
        body.bind("<Button-1>", self._do_copy)

        self._tip_win     = tip
        self._lbl         = lbl
        self._copied_lock = False
        self.app._register_hover_tooltip(self)
        self._start_poll()

    def _hide_win(self):
        self._cancel_show()
        self._cancel_poll()
        self._cancel_hide()
        self._copied_lock = False
        self._leave_since = None
        self._lbl         = None
        self.app._unregister_hover_tooltip(self)
        if self._tip_win:
            try:
                self._tip_win.destroy()
            except Exception:
                pass
            self._tip_win = None


class DownloadTooltip:
    """Glass hover menu for selecting resolution (MP4) or bitrate (MP3) + subtitles."""

    MP4_RESOLUTIONS = [2160, 1440, 1080, 960, 720, 540, 480, 360, 240, 144]
    MP3_BITRATES    = [320, 256, 224, 192, 160, 128, 96, 64, 32, 24, 16]
    GRACE_SEC       = 0.26

    def __init__(self, widget, url, title, fmt, app, is_live=False):
        self.widget       = widget
        self.url          = url
        self.title        = title
        self.fmt          = fmt
        self.app          = app
        self.is_live      = is_live
        self._tip_win     = None
        self._show_id     = None
        self._poll_id     = None
        self._leave_since = None

        widget.bind("<Enter>",   self._on_widget_enter, add="+")
        widget.bind("<Leave>",   self._on_widget_leave, add="+")
        widget.bind("<Destroy>", lambda _e: self._hide_win(), add="+")

    def _cancel_show(self):
        if self._show_id:
            try:
                self.widget.after_cancel(self._show_id)
            except Exception:
                pass
            self._show_id = None

    def _cancel_poll(self):
        if self._poll_id:
            try:
                self.widget.after_cancel(self._poll_id)
            except Exception:
                pass
            self._poll_id = None

    def _start_poll(self):
        self._cancel_poll()
        self._leave_since = None
        if not self.app._closing:
            self._poll_id = self.widget.after(80, self._poll)

    def _poll(self):
        if self.app._closing or not self._tip_win or not self._tip_win.winfo_exists() or not self.widget.winfo_exists():
            self._poll_id = None
            if self._tip_win:
                self._hide_win()
            return
        if _pointer_in_tooltip_zone(self.widget, self._tip_win, pad=6):
            self._leave_since = None
            self._poll_id = self.widget.after(80, self._poll)
        else:
            now = time.monotonic()
            if self._leave_since is None:
                self._leave_since = now
            if now - self._leave_since >= self.GRACE_SEC:
                self._poll_id = None
                self._hide_win()
            else:
                self._poll_id = self.widget.after(80, self._poll)

    def _on_widget_enter(self, _e=None):
        if self.app._closing:
            return
        self._leave_since = None
        if self._tip_win and self._tip_win.winfo_exists():
            return
        self._cancel_show()
        self._show_id = self.widget.after(260, self._show)

    def _on_widget_leave(self, _e=None):
        self._cancel_show()

    def _show(self):
        self._hide_win()
        if self.app._closing or not self.widget.winfo_exists():
            return

        tip, body = _make_glass_popup_shell(self.widget)
        is_mp4   = (self.fmt == "mp4")
        header_t = "MP4 QUALITY" if is_mp4 else "MP3 BITRATE"
        fg_color = CLR_ACCENT if is_mp4 else CLR_GOLD
        options  = self.MP4_RESOLUTIONS if is_mp4 else self.MP3_BITRATES
        suffix   = "p" if is_mp4 else " kbps"

        tk.Label(
            body, text=header_t, bg=CLR_POPUP_HEAD, fg=CLR_MUTED,
            font=(self.app.ui_font, 7, "bold"), padx=10, pady=5, anchor="w",
        ).pack(fill="x")
        tk.Frame(body, height=1, bg="#263042").pack(fill="x")

        def _make_handler(val):
            def _click(_e=None):
                self._cancel_poll()
                self._hide_win()
                if is_mp4:
                    self._show_sub_popup(val)
                else:
                    self.app._download(self.url, self.title, "mp3", quality=val, is_live=self.is_live)
            return _click

        for opt in options:
            if is_mp4 and opt == 2160:
                tag = "  4K"
            elif is_mp4 and opt == 1440:
                tag = "  2K"
            elif is_mp4 and opt >= 720:
                tag = "  HD"
            else:
                tag = ""
            lbl = tk.Label(
                body,
                text=f" {opt}{suffix}{tag}",
                bg=CLR_POPUP_BG,
                fg=fg_color,
                font=(self.app.ui_font, 8, "bold"),
                padx=10, pady=4,
                cursor="hand2",
                anchor="w",
                width=11,
            )
            lbl.pack(fill="x")
            lbl.bind("<Button-1>", _make_handler(opt))
            lbl.bind("<Enter>", lambda e, l=lbl: l.config(bg=CLR_POPUP_HOVER))
            lbl.bind("<Leave>", lambda e, l=lbl: l.config(bg=CLR_POPUP_BG))

        tip.update_idletasks()
        th = tip.winfo_reqheight()
        tw = tip.winfo_reqwidth()
        x, y = _clamp_popup_xy(
            self.widget, self.widget.winfo_rootx(), self.widget.winfo_rooty() - th - 2, tw, th,
        )
        _present_glass_popup(tip, x, y)

        self._tip_win = tip
        self.app._register_hover_tooltip(self)
        self._start_poll()

    def _hide_win(self):
        self._cancel_show()
        self._cancel_poll()
        self._leave_since = None
        self.app._unregister_hover_tooltip(self)
        if self._tip_win:
            try:
                self._tip_win.destroy()
            except Exception:
                pass
            self._tip_win = None

    def _show_sub_popup(self, resolution):
        self.app._close_active_popup()
        popup, body = _make_glass_popup_shell(self.widget)

        tk.Label(
            body,
            text=f"  MP4 {resolution}p — Subtitles",
            bg=CLR_POPUP_HEAD, fg=CLR_SUBTEXT,
            font=(self.app.ui_font, 8, "bold"),
            padx=10, pady=7, anchor="w",
        ).pack(fill="x")
        tk.Frame(body, height=1, bg="#263042").pack(fill="x")

        def _on_click_outside(e):
            if not popup.winfo_exists():
                self.app._unregister_popup(_on_click_outside)
                return
            wx, wy = popup.winfo_rootx(), popup.winfo_rooty()
            if wx <= e.x_root <= wx + popup.winfo_width() and wy <= e.y_root <= wy + popup.winfo_height():
                return
            _destroy()

        def _destroy(_e=None):
            self.app._unregister_popup(_on_click_outside)
            if popup.winfo_exists():
                popup.destroy()

        def _choose(lang):
            _destroy()
            self.app._download(self.url, self.title, "mp4",
                               quality=resolution, subtitle=lang, is_live=self.is_live)

        for text, lang, fg in [
            ("🇬🇷  Greek subtitles", "el",   CLR_ACCENT),
            ("🇬🇧  English subtitles",  "en",   CLR_ACCENT),
            ("🚫  No subtitles",     "none", CLR_DANGER),
        ]:
            is_def = (lang == self.app._default_subtitle)
            mark = "★ " if is_def else "   "
            lbl = tk.Label(
                body, text=f"{mark}{text}", bg=CLR_POPUP_BG, fg=fg,
                font=(self.app.ui_font, 9, "bold"),
                padx=12, pady=7, cursor="hand2", anchor="w", width=26,
            )
            lbl.pack(fill="x")
            lbl.bind("<Button-1>", lambda e, l=lang: _choose(l))
            lbl.bind("<Enter>", lambda e, lb=lbl: lb.config(bg=CLR_POPUP_HOVER))
            lbl.bind("<Leave>", lambda e, lb=lbl: lb.config(bg=CLR_POPUP_BG))

        popup.bind("<Escape>", _destroy)
        popup.update_idletasks()
        pw, ph = popup.winfo_reqwidth(), popup.winfo_reqheight()
        ptr_x, ptr_y = _safe_pointer_xy(self.widget)
        if ptr_x is None:
            ptr_x = self.widget.winfo_rootx() + max(self.widget.winfo_width(), self.widget.winfo_reqwidth()) // 2
            ptr_y = self.widget.winfo_rooty()
        px, py = _clamp_popup_xy(
            self.widget,
            ptr_x - pw // 2,
            ptr_y - ph - 8,
            pw, ph,
        )
        _present_glass_popup(popup, px, py)

        open_serial = self.app._last_click_serial
        self.app.after_idle(
            lambda: popup.winfo_exists() and self.app._register_popup(_on_click_outside, _destroy, ignore_serial=open_serial)
        )


# ══════════════════════════════════════════════════════════════════════════════
# Custom Obsidian Glass Widgets
# ══════════════════════════════════════════════════════════════════════════════

class GradientBar(tk.Canvas):
    """Horizontal bar with a responsive dark metallic/glass gradient."""

    def __init__(self, parent, renderer, height, top_hex, bot_hex,
                 top_line=None, bot_line=None, glow=False, **kw):
        super().__init__(parent, height=height, bg=bot_hex,
                         highlightthickness=0, bd=0, **kw)
        self._renderer = renderer
        self._bar_h    = height
        self._top_hex  = top_hex
        self._bot_hex  = bot_hex
        self._top_line = top_line
        self._bot_line = bot_line
        self._glow     = glow
        self._bg_item  = None
        self._bg_ref   = None
        self._last_w   = 0
        self._on_resize_cb = None

        self.bind("<Configure>", self._on_configure)

    def set_resize_callback(self, fn):
        self._on_resize_cb = fn

    def backdrop_spec(self, y_off):
        return (self._top_hex, self._bot_hex, self._bar_h, y_off)

    def _on_configure(self, event):
        w = max(10, event.width)
        if abs(w - self._last_w) >= 2:
            self._last_w = w
            photo = self._renderer.bar_bg(
                w, self._bar_h, self._top_hex, self._bot_hex,
                self._top_line, self._bot_line, self._glow,
            )
            self._bg_ref = photo
            if self._bg_item is None:
                self._bg_item = self.create_image(0, 0, anchor="nw", image=photo)
                self.tag_lower(self._bg_item)
            else:
                self.itemconfig(self._bg_item, image=photo)
        if self._on_resize_cb:
            self._on_resize_cb(w)


class GlassButton(tk.Label):
    """Anti-aliased glass button with gradients, specular border, and hover/pressed states."""

    STYLES = {
        "glass": {
            "normal": (GLASS_BTN_TOP, GLASS_BTN_BOT, GLASS_BTN_BDR_T, GLASS_BTN_BDR_B, CLR_TEXT, 18),
            "hover":  (GLASS_BTNH_TOP, GLASS_BTNH_BOT, GLASS_BTNH_BDR_T, GLASS_BTNH_BDR_B, "#ffffff", 28),
            "press":  (GLASS_BTNP_TOP, GLASS_BTNP_BOT, GLASS_BTNH_BDR_B, GLASS_BTN_BDR_B, CLR_ACCENT, 8),
            "dis":    ("#161920", "#111319", "#242834", "#181b24", "#4a5160", 6),
        },
        "accent": {
            "normal": (ACCENT_TOP, ACCENT_BOT, ACCENT_BDR_T, ACCENT_BDR_B, "#071413", 38),
            "hover":  (ACCENT_H_TOP, ACCENT_H_BOT, "#e4fffb", "#45b3a8", "#040d0c", 48),
            "press":  ("#48bcb0", "#3a9a90", "#6ed4c9", "#2c7a72", "#040d0c", 14),
            "dis":    ("#243332", "#1c2827", "#2e4240", "#1d2a29", "#5c706e", 8),
        },
        "danger": {
            "normal": ("#3a1f22", "#261416", "#8c444a", "#472226", CLR_DANGER, 18),
            "hover":  ("#4d272c", "#331a1d", "#ff8a80", "#8c444a", "#ffffff", 28),
            "press":  ("#291618", "#3a1f22", "#c46268", "#57282c", CLR_DANGER, 8),
            "dis":    ("#161920", "#111319", "#242834", "#181b24", "#4a5160", 6),
        },
        "mp4": {
            "normal": ("#1b252d", "#121820", "#3b6570", "#21323b", CLR_ACCENT, 16),
            "hover":  ("#21343c", "#16242b", "#7ef2e3", "#36706c", "#ffffff", 26),
            "press":  ("#121d24", "#192830", "#4bb8ad", "#244745", CLR_ACCENT, 8),
            "dis":    ("#161920", "#111319", "#242834", "#181b24", "#4a5160", 6),
        },
        "mp3": {
            "normal": ("#28231c", "#191612", "#6e5d3f", "#382f22", CLR_GOLD, 16),
            "hover":  ("#362e22", "#241f17", "#ffd98a", "#786239", "#fff4d9", 26),
            "press":  ("#1d1914", "#29231b", "#b59657", "#4d3f25", CLR_GOLD, 8),
            "dis":    ("#161920", "#111319", "#242834", "#181b24", "#4a5160", 6),
        },
        "subtle": {
            "normal": ("#1b1f29", "#13161e", "#2d3342", "#1c202b", CLR_SUBTEXT, 10),
            "hover":  ("#252b38", "#1a1f29", "#5b6a82", "#2c3445", CLR_ACCENT, 20),
            "press":  ("#12151c", "#1a1f29", "#3f4a5e", "#222733", CLR_ACCENT, 6),
            "dis":    ("#151820", "#111319", "#222630", "#181b24", "#454c5a", 4),
        },
        "donate": {
            "normal": ("#2b1d2b", "#1b121c", "#7a4469", "#3d2236", "#f5a3d0", 16),
            "hover":  ("#3b253a", "#261827", "#f472b6", "#8c426e", "#ffffff", 26),
            "press":  ("#1e141f", "#2c1d2c", "#c95b96", "#4d2840", "#f5a3d0", 8),
            "dis":    ("#161920", "#111319", "#242834", "#181b24", "#4a5160", 6),
        },
    }

    def __init__(self, parent, renderer, text="", command=None,
                 width=90, height=30, radius=8, style="glass",
                 font=None, bg_hex=None, backdrop_grad=None, **kw):
        self._renderer      = renderer
        self._command       = command
        self._box_w         = width
        self._box_h         = height
        self._radius        = radius
        self._style_name    = style
        self._bg_hex        = bg_hex
        self._backdrop_grad = backdrop_grad
        self._state         = "normal"
        self._disabled      = False
        self._hovered       = False
        self._custom_fg     = None

        super().__init__(
            parent,
            text=text,
            compound="center",
            font=font,
            bd=0,
            highlightthickness=0,
            padx=0,
            pady=0,
            cursor="hand2",
            **kw,
        )
        self._refresh()

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    def _refresh(self):
        spec = self.STYLES.get(self._style_name, self.STYLES["glass"])
        key = "dis" if self._disabled else self._state
        top, bot, bt, bb, fg, gloss = spec[key]
        if self._custom_fg and not self._disabled and key == "normal":
            fg = self._custom_fg
        img = self._renderer.glass_panel(
            self._box_w, self._box_h, top, bot, bt, bb,
            radius=self._radius, gloss=gloss,
            bg_hex=self._bg_hex, backdrop_grad=self._backdrop_grad,
        )
        self._img_ref = img
        super().configure(image=img, fg=fg,
                          cursor="" if self._disabled else "hand2")

    def set_backdrop_grad(self, backdrop_grad):
        if self._backdrop_grad != backdrop_grad:
            self._backdrop_grad = backdrop_grad
            self._refresh()

    def set_state(self, state):
        self._disabled = (state == "disabled")
        if self._disabled:
            self._state = "normal"
            self._hovered = False
        self._refresh()

    def set_text(self, text, fg=None):
        self._custom_fg = fg
        super().configure(text=text)
        self._refresh()

    def _on_enter(self, _e=None):
        if self._disabled:
            return
        self._hovered = True
        self._state = "hover"
        self._refresh()

    def _on_leave(self, _e=None):
        self._hovered = False
        if self._disabled:
            return
        self._state = "normal"
        self._refresh()

    def _on_press(self, _e=None):
        if self._disabled:
            return
        self._state = "press"
        self._refresh()

    def _on_release(self, e=None):
        if self._disabled:
            return
        inside = (
            e is not None
            and 0 <= e.x <= self.winfo_width()
            and 0 <= e.y <= self.winfo_height()
        )
        self._state = "hover" if (self._hovered and inside) else "normal"
        self._refresh()
        if inside and self._command:
            self._command()

    def set_command(self, command):
        self._command = command


class GlassSearchBar(tk.Canvas):
    """Pill-shaped frosted dark-glass search box with focus glow and clear button."""

    def __init__(self, parent, renderer, textvariable, on_search, ui_font,
                 width=420, height=38, backdrop_grad=None, px_fn=None):
        super().__init__(parent, width=width, height=height,
                         bg=BAR1_BOT, highlightthickness=0, bd=0)
        self._renderer      = renderer
        self._var           = textvariable
        self._on_search     = on_search
        self._box_w         = width
        self._box_h         = height
        self._backdrop_grad = backdrop_grad
        self._focused       = False
        self._bg_item       = None
        self._bg_ref        = None
        scale               = max(1.0, height / 38.0)
        self._px            = px_fn or (lambda v, sc=scale: int(round(v * sc)))
        px                  = self._px
        self._entry_pad     = px(68)
        self._clear_off     = px(17)

        self._render_bg()

        self._icon_item = self.create_text(
            px(18), height // 2, text="⌕", fill=CLR_SUBTEXT,
            font=(ui_font, 14), anchor="center",
        )

        self.entry = tk.Entry(
            self,
            textvariable=self._var,
            font=(ui_font, 11),
            bg="#0e1118",
            fg=CLR_TEXT,
            insertbackground=CLR_ACCENT,
            selectbackground="#295957",
            selectforeground="#ffffff",
            relief="flat",
            bd=0,
            highlightthickness=0,
        )
        self._entry_win = self.create_window(
            px(34), height // 2, window=self.entry, anchor="w",
            width=max(px(80), width - self._entry_pad), height=max(16, height - px(12)),
        )

        self._clear_item = self.create_text(
            width - self._clear_off, height // 2, text="", fill=CLR_MUTED,
            font=(ui_font, 10, "bold"), anchor="center", tags="clear_btn",
        )
        self.tag_bind("clear_btn", "<Button-1>", self._clear_text)
        self.tag_bind("clear_btn", "<Enter>",
                      lambda e: (self.itemconfig(self._clear_item, fill=CLR_TEXT),
                                 self.config(cursor="hand2")))
        self.tag_bind("clear_btn", "<Leave>",
                      lambda e: (self.itemconfig(self._clear_item, fill=CLR_MUTED),
                                 self.config(cursor="")))

        self.entry.bind("<Return>", lambda e: self._on_search())
        self.entry.bind("<FocusIn>", self._on_focus_in)
        self.entry.bind("<FocusOut>", self._on_focus_out)
        self._var.trace_add("write", self._update_clear_btn)

    def resize_width(self, new_w):
        new_w = max(self._px(160), int(new_w))
        if abs(new_w - self._box_w) < 2:
            return
        self._box_w = new_w
        self.configure(width=new_w)
        self._render_bg()
        self.itemconfig(self._entry_win, width=max(self._px(80), new_w - self._entry_pad))
        self.coords(self._clear_item, new_w - self._clear_off, self._box_h // 2)

    def _render_bg(self):
        if self._focused:
            bt, bb = CLR_ACCENT, "#336e6a"
            top, bot = "#10141c", "#0c0f16"
        else:
            bt, bb = "#363e4f", "#1e232e"
            top, bot = "#0f1219", "#0c0e14"

        photo = self._renderer.glass_panel(
            self._box_w, self._box_h, top, bot, bt, bb,
            radius=self._box_h // 2, gloss=10,
            backdrop_grad=self._backdrop_grad,
        )
        self._bg_ref = photo
        if self._bg_item is None:
            self._bg_item = self.create_image(0, 0, anchor="nw", image=photo)
            self.tag_lower(self._bg_item)
        else:
            self.itemconfig(self._bg_item, image=photo)

    def _on_focus_in(self, _e=None):
        self._focused = True
        self._render_bg()
        self.itemconfig(self._icon_item, fill=CLR_ACCENT)

    def _on_focus_out(self, _e=None):
        self._focused = False
        self._render_bg()
        self.itemconfig(self._icon_item, fill=CLR_SUBTEXT)

    def _update_clear_btn(self, *_):
        has_txt = bool(self._var.get())
        self.itemconfig(self._clear_item, text="✕" if has_txt else "")

    def _clear_text(self, _e=None):
        self._var.set("")
        self.entry.focus_set()


class GlassStepper(tk.Canvas):
    """Modern glass stepper [ Label | −  val  + ] replacing the legacy Spinbox."""

    def __init__(self, parent, renderer, label, value, min_val, max_val,
                 step=1, on_change=None, ui_font="Arial", width=116, height=28,
                 backdrop_grad=None):
        super().__init__(parent, width=width, height=height,
                         bg=BAR2_BOT, highlightthickness=0, bd=0)
        self._renderer      = renderer
        self._val           = value
        self._min           = min_val
        self._max           = max_val
        self._step          = step
        self._on_change     = on_change
        self._box_w         = width
        self._box_h         = height
        self._backdrop_grad = backdrop_grad

        photo = renderer.glass_panel(
            width, height, "#1a1e28", "#12151d", "#343b4d", "#1d212c",
            radius=8, gloss=14, backdrop_grad=backdrop_grad,
        )
        self._bg_ref = photo
        self.create_image(0, 0, anchor="nw", image=photo)

        cy = height // 2
        lbl_font = tkfont.Font(family=ui_font, size=8, weight="bold")
        lbl_pad = max(8, int(round(height * 0.34)))
        self.create_text(lbl_pad, cy, text=label, fill=CLR_MUTED,
                         font=lbl_font, anchor="w")

        val_font = tkfont.Font(family=ui_font, size=9, weight="bold")
        max_val_w = max(24, val_font.measure(str(max_val)) + 10)
        btn_zone = max(20, int(round(height * 0.74)))
        div_x = max(int(round(width * 0.34)), lbl_pad + lbl_font.measure(label) + 7)
        div_x = min(div_x, max(24, width - btn_zone * 2 - max_val_w))
        self.create_line(div_x, 6, div_x, height - 6, fill="#282e3d")

        mx = div_x + btn_zone // 2
        self._minus = self.create_text(mx, cy - 1, text="−", fill=CLR_SUBTEXT,
                                       font=(ui_font, 11, "bold"), tags="minus")
        self.create_rectangle(div_x + 2, 2, div_x + btn_zone, height - 2,
                              fill="", outline="", tags="minus")

        vx = (div_x + btn_zone + width - btn_zone) // 2
        self._val_item = self.create_text(vx, cy, text=str(value), fill=CLR_TEXT,
                                          font=(ui_font, 9, "bold"))

        px = width - btn_zone // 2
        self._plus = self.create_text(px, cy - 1, text="+", fill=CLR_SUBTEXT,
                                      font=(ui_font, 11, "bold"), tags="plus")
        self.create_rectangle(width - btn_zone, 2, width - 2, height - 2,
                              fill="", outline="", tags="plus")

        self.tag_bind("minus", "<Button-1>", lambda e: self._bump(-self._step))
        self.tag_bind("plus",  "<Button-1>", lambda e: self._bump(+self._step))
        self.tag_bind("minus", "<Enter>", lambda e: (self.itemconfig(self._minus, fill=CLR_ACCENT), self.config(cursor="hand2")))
        self.tag_bind("minus", "<Leave>", lambda e: (self.itemconfig(self._minus, fill=CLR_SUBTEXT), self.config(cursor="")))
        self.tag_bind("plus",  "<Enter>", lambda e: (self.itemconfig(self._plus, fill=CLR_ACCENT), self.config(cursor="hand2")))
        self.tag_bind("plus",  "<Leave>", lambda e: (self.itemconfig(self._plus, fill=CLR_SUBTEXT), self.config(cursor="")))

        self.bind("<MouseWheel>", lambda e: (self._bump(self._step if e.delta > 0 else -self._step), "break")[1])
        self.bind("<Button-4>",   lambda e: (self._bump(+self._step), "break")[1])
        self.bind("<Button-5>",   lambda e: (self._bump(-self._step), "break")[1])

    def _bump(self, delta):
        nv = max(self._min, min(self._max, self._val + delta))
        if nv == self._val:
            return
        self._val = nv
        self.itemconfig(self._val_item, text=str(nv))
        if self._on_change:
            self._on_change(nv)


class GlassScrollbar(tk.Canvas):
    """Ultra-thin custom obsidian/silver pill scrollbar."""

    def __init__(self, parent, command, width=10):
        super().__init__(parent, width=width, bg=BG_CANVAS,
                         highlightthickness=0, bd=0)
        self._command   = command
        self._box_w     = width
        self._first     = 0.0
        self._last      = 1.0
        self._dragging  = False
        self._hovered   = False
        self._drag_off  = 0.0

        self.bind("<Configure>",       lambda e: self._redraw())
        self.bind("<Enter>",           self._on_enter)
        self.bind("<Leave>",           self._on_leave)
        self.bind("<ButtonPress-1>",   self._on_press)
        self.bind("<B1-Motion>",       self._on_motion)
        self.bind("<ButtonRelease-1>", self._on_release)

    def set(self, first, last):
        self._first = float(first)
        self._last  = float(last)
        self._redraw()

    def _thumb_bounds(self):
        h = max(1, self.winfo_height())
        pad = 4
        usable = max(1, h - 2 * pad)
        y1 = pad + self._first * usable
        y2 = pad + self._last * usable
        min_h = 30
        if y2 - y1 < min_h:
            mid = (y1 + y2) / 2
            y1 = max(pad, min(h - pad - min_h, mid - min_h / 2))
            y2 = y1 + min_h
        return y1, y2

    def _redraw(self):
        self.delete("all")
        h = self.winfo_height()
        if h < 10:
            return
        cx = self._box_w // 2
        self.create_line(cx, 6, cx, h - 6, fill="#141821", width=2)

        if self._first <= 0.001 and self._last >= 0.999:
            return

        y1, y2 = self._thumb_bounds()
        if self._dragging:
            color = CLR_ACCENT
        elif self._hovered:
            color = "#5c667d"
        else:
            color = "#2d3342"

        x1, x2 = 2, self._box_w - 2
        r = (x2 - x1) / 2
        self.create_oval(x1, y1, x2, y1 + 2 * r, fill=color, outline="")
        self.create_oval(x1, y2 - 2 * r, x2, y2, fill=color, outline="")
        self.create_rectangle(x1, y1 + r, x2, y2 - r, fill=color, outline="")

    def _on_enter(self, _e):
        self._hovered = True
        self._redraw()

    def _on_leave(self, _e):
        self._hovered = False
        if not self._dragging:
            self._redraw()

    def _y_to_moveto(self, top_y):
        usable = max(1.0, self.winfo_height() - 8.0)
        visible = max(0.0, min(1.0, self._last - self._first))
        thumb_h = max(30.0, visible * usable)
        travel = max(1.0, usable - thumb_h)
        ratio = max(0.0, min(1.0, (top_y - 4.0) / travel))
        return ratio * max(0.0, 1.0 - visible)

    def _on_press(self, e):
        if self._first <= 0.001 and self._last >= 0.999:
            return
        y1, y2 = self._thumb_bounds()
        if y1 <= e.y <= y2:
            self._dragging = True
            self._drag_off = e.y - y1
        else:
            half_thumb = (y2 - y1) / 2.0
            self._command("moveto", self._y_to_moveto(e.y - half_thumb))
            self._dragging = True
            self._drag_off = half_thumb
        self._redraw()

    def _on_motion(self, e):
        if not self._dragging:
            return
        self._command("moveto", self._y_to_moveto(e.y - self._drag_off))

    def _on_release(self, _e):
        self._dragging = False
        self._redraw()


class StatusBadge:
    """Dynamic frosted-glass status pill on the Header Bar with quantized cache, tooltip & folder click."""

    TIP_DELAY_MS = 380

    def __init__(self, canvas, renderer, ui_font, on_change=None):
        self._canvas        = canvas
        self._renderer      = renderer
        self._pill_renderer = GlassRenderer(cache_limit=64)
        self._ui_font       = ui_font
        self._font          = tkfont.Font(family=ui_font, size=9)
        self._on_change     = on_change
        self._text          = ""
        self._folder        = None
        self._x_right       = 800
        self._y_center      = 32
        self._max_w         = 520
        self._bg_item       = None
        self._dot_item      = None
        self._txt_item      = None
        self._bg_normal_ref = None
        self._bg_hover_ref  = None
        self._hovered       = False
        self._closed        = False
        self._tip_win       = None
        self._tip_after_id  = None
        self._tip_poll_id   = None
        self._pill_rect     = (0, 0, 0, 0)

        self._canvas.bind("<Motion>",   self._on_motion,       add="+")
        self._canvas.bind("<Leave>",    self._on_canvas_leave, add="+")
        self._canvas.bind("<Button-1>", self._on_canvas_click, add="+")

    def close(self):
        self._closed = True
        self._hovered = False
        self._hide_tip()

    def needed_width(self):
        if not self._text:
            return 0
        raw = max(76, self._font.measure(self._text) + 34)
        return ((raw + 11) // 12) * 12

    def set_anchor(self, x_right, y_center, max_w=None):
        if self._closed:
            return
        self._x_right  = x_right
        self._y_center = y_center
        if max_w is not None:
            self._max_w = max(120, int(max_w))
        self._render()

    def config(self, text="", folder=None):
        if self._closed:
            return
        self._text   = _strip_ansi(text or "").strip()
        self._folder = folder
        self._hovered = False
        self._hide_tip()
        try:
            self._canvas.config(cursor="")
        except Exception:
            pass
        if self._on_change:
            self._on_change()
        else:
            self._render()

    configure = config

    def _dot_color(self, txt):
        if txt.startswith("✓"):
            return "#5eead4"
        if txt.startswith(("✗", "⏹")) or "missing" in txt.lower() or "timeout" in txt.lower():
            return CLR_DANGER
        if txt.startswith(("⬇", "▶", "⚙")):
            return CLR_GOLD
        return CLR_ACCENT

    def _fit_text(self, txt, max_px):
        if self._font.measure(txt) <= max_px:
            return txt
        if self._folder and "→ " in txt:
            prefix, path = txt.split("→ ", 1)
            prefix = prefix.strip()
            sep = " → …"
            if self._font.measure(prefix + sep) >= max_px - 70 and "(" in prefix:
                prefix = prefix.split("(", 1)[0].strip()
            if self._font.measure(prefix + sep) < max_px - 40:
                lo, hi = 1, len(path)
                best = ""
                while lo <= hi:
                    mid = (lo + hi) // 2
                    tail = path[-mid:]
                    cand = prefix + sep + tail
                    if self._font.measure(cand) <= max_px:
                        best = cand
                        lo = mid + 1
                    else:
                        hi = mid - 1
                if best:
                    return best
        lo, hi = 1, len(txt)
        best = "…"
        while lo <= hi:
            mid = (lo + hi) // 2
            cand = txt[:mid].rstrip() + "…"
            if self._font.measure(cand) <= max_px:
                best = cand
                lo = mid + 1
            else:
                hi = mid - 1
        return best

    def _point_in_pill(self, x, y):
        x0, y0, x1, y1 = self._pill_rect
        return (x1 > x0) and (x0 <= x <= x1) and (y0 <= y <= y1)

    def _pointer_in_pill_screen(self):
        try:
            if self._closed or not self._canvas.winfo_exists():
                return False
            x0, y0, x1, y1 = self._pill_rect
            if x1 <= x0:
                return False
            raw_x, raw_y = _safe_pointer_xy(self._canvas)
            if raw_x is None:
                return False
            px = raw_x - self._canvas.winfo_rootx()
            py = raw_y - self._canvas.winfo_rooty()
            return (x0 <= px <= x1) and (y0 <= py <= y1)
        except Exception:
            return False

    def _render(self):
        if self._closed:
            return
        try:
            if not self._canvas.winfo_exists():
                return
        except Exception:
            return
        for item in (self._bg_item, self._dot_item, self._txt_item):
            if item is not None:
                self._canvas.delete(item)
        self._bg_item = self._dot_item = self._txt_item = None

        if not self._text:
            self._pill_rect = (0, 0, 0, 0)
            self._bg_normal_ref = None
            self._bg_hover_ref  = None
            return

        max_text_px = max(60, self._max_w - 34)
        shown = self._fit_text(self._text, max_text_px)
        tw = self._font.measure(shown)
        raw_pw = max(76, tw + 34)
        pw = min(self._max_w, ((raw_pw + 11) // 12) * 12)
        ph = max(26, self._font.metrics("linespace") + 10)
        x0 = int(self._x_right - pw)
        y0 = int(self._y_center - ph // 2)
        self._pill_rect = (x0, y0, x0 + pw, y0 + ph)

        bdrop = self._canvas.backdrop_spec(y0)
        self._bg_normal_ref = self._pill_renderer.glass_panel(
            pw, ph, "#181d27", "#11141c", "#343e52", "#1e2430",
            radius=ph // 2, gloss=12, backdrop_grad=bdrop,
        )
        if self._folder:
            self._bg_hover_ref = self._pill_renderer.glass_panel(
                pw, ph, "#1e2733", "#141a24", CLR_ACCENT, "#316863",
                radius=ph // 2, gloss=14, backdrop_grad=bdrop,
            )
        else:
            self._bg_hover_ref = self._bg_normal_ref

        active_hover = self._hovered and bool(self._folder)
        self._bg_item = self._canvas.create_image(
            x0, y0, anchor="nw",
            image=self._bg_hover_ref if active_hover else self._bg_normal_ref,
        )

        dot_c = self._dot_color(self._text)
        dx, dy = x0 + 13, self._y_center
        self._dot_item = self._canvas.create_oval(
            dx - 3, dy - 3, dx + 3, dy + 3, fill=dot_c, outline="",
        )
        self._txt_item = self._canvas.create_text(
            x0 + 23, self._y_center, text=shown,
            fill=CLR_ACCENT if active_hover else CLR_TEXT,
            font=self._font, anchor="w",
        )

    def _apply_hover_visual(self):
        if self._closed or not self._bg_item:
            return
        try:
            active_hover = self._hovered and bool(self._folder)
            img = self._bg_hover_ref if active_hover else self._bg_normal_ref
            if img is not None:
                self._canvas.itemconfig(self._bg_item, image=img)
            if self._txt_item is not None:
                self._canvas.itemconfig(
                    self._txt_item,
                    fill=CLR_ACCENT if active_hover else CLR_TEXT,
                )
            self._canvas.config(cursor="hand2" if active_hover else "")
        except Exception:
            pass

    def _on_motion(self, event):
        if self._closed or not self._text:
            return
        inside = self._point_in_pill(event.x, event.y)
        if inside and not self._hovered:
            self._hovered = True
            self._apply_hover_visual()
            if self._folder or self._font.measure(self._text) > max(60, self._max_w - 34):
                self._schedule_tip()
        elif not inside and self._hovered:
            self._leave_pill()

    def _on_canvas_leave(self, _e=None):
        if self._hovered or self._tip_win or self._tip_after_id:
            self._leave_pill()

    def _leave_pill(self):
        self._hovered = False
        self._hide_tip()
        self._apply_hover_visual()

    def _on_canvas_click(self, event):
        if self._closed or not self._folder or not self._point_in_pill(event.x, event.y):
            return
        if not os.path.isdir(self._folder):
            return
        self._hide_tip()
        try:
            if IS_WINDOWS:
                os.startfile(self._folder)
            elif IS_MAC:
                subprocess.Popen(
                    ["open", self._folder],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                    env=_clean_system_env(),
                    start_new_session=True,
                )
            else:
                subprocess.Popen(
                    ["xdg-open", self._folder],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                    env=_clean_system_env(),
                    start_new_session=True,
                )
        except Exception:
            pass

    def _cancel_tip_timers(self):
        if self._tip_after_id:
            try:
                self._canvas.after_cancel(self._tip_after_id)
            except Exception:
                pass
            self._tip_after_id = None
        if self._tip_poll_id:
            try:
                self._canvas.after_cancel(self._tip_poll_id)
            except Exception:
                pass
            self._tip_poll_id = None

    def _schedule_tip(self):
        self._cancel_tip_timers()
        if not self._closed and self._canvas.winfo_exists():
            self._tip_after_id = self._canvas.after(self.TIP_DELAY_MS, self._show_tip)

    def _poll_tip(self):
        self._tip_poll_id = None
        if self._closed or not self._tip_win:
            return
        if not self._pointer_in_pill_screen():
            self._leave_pill()
            return
        try:
            if self._canvas.winfo_exists():
                self._tip_poll_id = self._canvas.after(120, self._poll_tip)
        except Exception:
            self._hide_tip()

    def _show_tip(self):
        self._tip_after_id = None
        self._hide_tip()
        if self._closed or not self._hovered or not self._text:
            return
        if not self._pointer_in_pill_screen():
            self._hovered = False
            self._apply_hover_visual()
            return
        tip, body = _make_glass_popup_shell(self._canvas)
        tk.Label(
            body, text=self._text, bg=CLR_POPUP_BG, fg=CLR_TEXT,
            font=(self._ui_font, 9, "bold"), padx=12, pady=6, anchor="w",
        ).pack(fill="x")
        if self._folder:
            tk.Label(
                body, text="📂 Click to open download folder",
                bg=CLR_POPUP_HEAD, fg=CLR_ACCENT,
                font=(self._ui_font, 8), padx=12, pady=4, anchor="w",
            ).pack(fill="x")
        tip.update_idletasks()
        tw, th = tip.winfo_reqwidth(), tip.winfo_reqheight()
        _x0, _y0, x1, y1 = self._pill_rect
        rx = self._canvas.winfo_rootx() + x1 - tw
        ry = self._canvas.winfo_rooty() + y1 + 8
        rx, ry = _clamp_popup_xy(self._canvas, rx, ry, tw, th)
        _present_glass_popup(tip, rx, ry)
        self._tip_win = tip
        self._tip_poll_id = self._canvas.after(120, self._poll_tip)

    def _hide_tip(self):
        self._cancel_tip_timers()
        if self._tip_win:
            try:
                self._tip_win.destroy()
            except Exception:
                pass
            self._tip_win = None


# ── Glassmorphic Video Card (High-DPI Aware) ────────────────────────────────

class GlassCard(tk.Canvas):
    """Unified glass video card with dynamic High-DPI height/buttons, 16:9 thumbnail & hover play."""

    def __init__(self, parent, app, video, tw, th, placeholder_photo):
        self.app   = app
        self.tw    = tw
        self.th    = th
        px         = app._px
        self.pad   = px(8)

        title_lh = max(px(15), app.font_title.metrics("linespace"))
        ch_lh    = max(px(13), app.font_channel.metrics("linespace"))
        btn_lh   = app.font_card_btn.metrics("linespace")
        btn_h    = max(px(24), ch_lh + px(10), btn_lh + px(10))

        sep_y   = self.pad + th + px(6)
        title_y = sep_y + px(7)
        ch_y    = title_y + (title_lh * 2) + px(5)
        btn_y   = ch_y + ch_lh + px(10)

        self._btn_y = btn_y
        self.card_w = tw + self.pad * 2
        self.card_h = btn_y + btn_h + self.pad + px(4)

        super().__init__(
            parent,
            width=self.card_w,
            height=self.card_h,
            bg=BG_CANVAS,
            highlightthickness=0,
            bd=0,
        )

        self._vid          = video.get("id") or ""
        self._title        = video.get("title") or "No title"
        self._url          = _resolve_video_url(video)
        self._is_live      = bool(video.get("is_live") or video.get("live_status") == "is_live")
        ch_id              = video.get("channel_id") or video.get("playlist_channel_id") or ""
        self._uploader     = (
            video.get("uploader")
            or video.get("channel")
            or video.get("playlist_uploader")
            or video.get("playlist_channel")
            or "Unknown channel"
        )
        self._uploader_url = (
            video.get("uploader_url")
            or video.get("channel_url")
            or video.get("playlist_uploader_url")
            or video.get("playlist_channel_url")
            or (f"https://www.youtube.com/channel/{ch_id}" if ch_id else "")
        )
        self._hovered      = False
        self._thumb_photo  = placeholder_photo
        self._play_item    = None
        self._dur_pill_ref = None

        card_r = max(10, px(13))
        self._bg_normal = app.renderer.glass_panel(
            self.card_w, self.card_h,
            CARD_TOP, CARD_BOT, CARD_BDR_TOP, CARD_BDR_BOT,
            radius=card_r, gloss=16, bg_hex=BG_CANVAS, shadow=True,
        )
        self._bg_hover = app.renderer.glass_panel(
            self.card_w, self.card_h,
            CARD_H_TOP, CARD_H_BOT, CARD_H_BDR_TOP, CARD_H_BDR_BOT,
            radius=card_r, gloss=24, bg_hex=BG_CANVAS, shadow=True,
        )
        self._bg_item = self.create_image(0, 0, anchor="nw", image=self._bg_normal)

        tx, ty = self.pad, self.pad
        self._thumb_item = self.create_image(
            tx, ty, anchor="nw", image=placeholder_photo, tags="thumb",
        )

        dur_str = self._format_duration(video)
        if dur_str:
            dfont = app.font_dur
            dw = dfont.measure(dur_str) + px(14)
            dh = max(px(19), dfont.metrics("linespace") + px(4))
            dpill = app.renderer.duration_pill(dw, dh)
            self._dur_pill_ref = dpill
            dpx = tx + tw - dw - px(6)
            dpy = ty + th - dh - px(6)
            self.create_image(dpx, dpy, anchor="nw", image=dpill, tags="thumb")
            self.create_text(
                dpx + dw // 2, dpy + dh // 2, text=dur_str,
                fill="#f2f6fa", font=dfont, anchor="center", tags="thumb",
            )

        self.create_line(self.pad + 2, sep_y, self.card_w - self.pad - 2, sep_y,
                         fill="#272c38")

        clamped_title = self._clamp_two_lines(self._title, app.font_title, tw - 4)
        self._title_item = self.create_text(
            self.pad + 2, title_y,
            text=clamped_title,
            fill=CLR_TEXT,
            font=app.font_title,
            anchor="nw",
            tags="title",
        )

        ch_text = self._clamp_one_line(self._uploader, app.font_channel, tw - 4)
        self._ch_item = self.create_text(
            self.pad + 2, ch_y,
            text=ch_text,
            fill=CLR_CHANNEL,
            font=app.font_channel,
            anchor="nw",
            tags="channel",
        )

        self._btn_slice_normal = (CARD_TOP, CARD_BOT, self.card_h, btn_y)
        self._btn_slice_hover  = (CARD_H_TOP, CARD_H_BOT, self.card_h, btn_y)

        btn_r   = max(6, px(7))
        btn_gap = px(6)
        btn_pad = px(16)
        link_w  = max(px(30), app.font_card_link.measure("🔗") + px(12))
        mp3_w   = max(px(58), app.font_card_btn.measure("⬇ MP3") + btn_pad)
        mp4_w   = max(px(58), app.font_card_btn.measure("⬇ MP4") + btn_pad)

        # Guard for very narrow cards so buttons never overlap
        avail_btns_w = max(px(120), self.card_w - self.pad * 2 - px(2))
        if link_w + mp4_w + mp3_w + btn_gap * 2 > avail_btns_w:
            min_link = max(px(24), app.font_card_link.measure("🔗") + px(6))
            link_w = max(min_link, min(link_w, avail_btns_w - (mp4_w + mp3_w + btn_gap * 2)))
            if link_w + mp4_w + mp3_w + btn_gap * 2 > avail_btns_w:
                half_w = max(px(44), (avail_btns_w - link_w - btn_gap * 2) // 2)
                mp4_w = min(mp4_w, half_w)
                mp3_w = min(mp3_w, half_w)

        self._link_btn = GlassButton(
            self, app.renderer, text="🔗", width=link_w, height=btn_h, radius=btn_r,
            style="subtle", font=app.font_card_link,
            backdrop_grad=self._btn_slice_normal,
        )
        self.create_window(self.pad + 1, btn_y, anchor="nw", window=self._link_btn)
        self._url_tooltip = URLTooltip(self._link_btn, self._url, app)
        self._link_btn.set_command(self._url_tooltip.copy_now)

        self._mp3_btn = GlassButton(
            self, app.renderer, text="⬇ MP3",
            command=lambda: app._download(self._url, self._title, "mp3", is_live=self._is_live),
            width=mp3_w, height=btn_h, radius=btn_r,
            style="mp3", font=app.font_card_btn,
            backdrop_grad=self._btn_slice_normal,
        )
        self.create_window(self.card_w - self.pad - 1, btn_y, anchor="ne", window=self._mp3_btn)
        DownloadTooltip(self._mp3_btn, self._url, self._title, "mp3", app, is_live=self._is_live)

        self._mp4_btn = GlassButton(
            self, app.renderer, text="⬇ MP4",
            command=lambda: app._download(
                self._url, self._title, "mp4", subtitle=app._default_subtitle, is_live=self._is_live
            ),
            width=mp4_w, height=btn_h, radius=btn_r,
            style="mp4", font=app.font_card_btn,
            backdrop_grad=self._btn_slice_normal,
        )
        self.create_window(
            self.card_w - self.pad - 1 - mp3_w - btn_gap, btn_y,
            anchor="ne", window=self._mp4_btn,
        )
        DownloadTooltip(self._mp4_btn, self._url, self._title, "mp4", app, is_live=self._is_live)

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        for child in (self._link_btn, self._mp3_btn, self._mp4_btn):
            child.bind("<Enter>", self._on_enter, add="+")
            child.bind("<Leave>", self._on_leave, add="+")

        self.tag_bind("thumb", "<Enter>", self._on_thumb_enter)
        self.tag_bind("thumb", "<Leave>", self._on_thumb_leave)
        self.tag_bind("thumb", "<Button-1>", self._on_play_click)

        self.tag_bind("title", "<Enter>", lambda e: self.config(cursor="hand2"))
        self.tag_bind("title", "<Leave>", lambda e: self.config(cursor=""))
        self.tag_bind("title", "<Button-1>", self._on_play_click)

        self.tag_bind("channel", "<Enter>", self._on_ch_enter)
        self.tag_bind("channel", "<Leave>", self._on_ch_leave)
        self.tag_bind("channel", "<Button-1>",
                      lambda e: app._show_channel_home(self._uploader_url, self._uploader))

    @staticmethod
    def _format_duration(v):
        dur_str = v.get("duration_string", "")
        if dur_str:
            return dur_str
        raw_dur = v.get("duration")
        if raw_dur:
            secs = int(raw_dur)
            h, m = divmod(secs, 3600)
            m, s = divmod(m, 60)
            return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"
        return ""

    @staticmethod
    def _clamp_one_line(text, font, max_w):
        text = " ".join((text or "").split())
        if not text:
            return ""
        if font.measure(text) <= max_w:
            return text
        lo, hi = 0, len(text)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if font.measure(text[:mid].rstrip(" .…") + "…") <= max_w:
                lo = mid
            else:
                hi = mid - 1
        return text[:max(1, lo)].rstrip(" .…") + "…"

    @classmethod
    def _clamp_two_lines(cls, text, font, max_w):
        """Cleanly truncates text to at most 2 lines without double ellipses or a 3rd line."""
        words = (text or "").split()
        if not words:
            return ""
        lines = []
        idx = 0
        n = len(words)

        while idx < n and len(lines) < 2:
            cur = ""
            while idx < n:
                w = words[idx]
                trial = f"{cur} {w}".strip()
                if font.measure(trial) <= max_w:
                    cur = trial
                    idx += 1
                else:
                    if not cur:
                        # Overly long word — trim precisely to max_w
                        lo, hi = 1, len(w)
                        while lo < hi:
                            mid = (lo + hi + 1) // 2
                            if font.measure(w[:mid]) <= max_w:
                                lo = mid
                            else:
                                hi = mid - 1
                        cur = w[:lo]
                        rem = w[lo:]
                        if rem:
                            words[idx] = rem
                        else:
                            idx += 1
                    break
            lines.append(cur)

        if idx < n and len(lines) == 2:
            tail = lines[1]
            # Append as much of the remaining words as fits with a single '…'
            full_line2 = f"{tail} {' '.join(words[idx:])}".strip()
            lines[1] = cls._clamp_one_line(full_line2, font, max_w)
        elif len(lines) == 2 and font.measure(lines[1]) > max_w:
            lines[1] = cls._clamp_one_line(lines[1], font, max_w)

        return "\n".join(lines[:2])

    def set_thumbnail(self, photo):
        self._thumb_photo = photo
        self.itemconfig(self._thumb_item, image=photo)

    def _on_enter(self, _e=None):
        if not self._hovered:
            self._hovered = True
            self.itemconfig(self._bg_item, image=self._bg_hover)
            for b in (self._link_btn, self._mp3_btn, self._mp4_btn):
                b.set_backdrop_grad(self._btn_slice_hover)

    def _on_leave(self, _e=None):
        try:
            px, py = _safe_pointer_xy(self)
            wx, wy = self.winfo_rootx(), self.winfo_rooty()
            if px is not None and wx <= px <= wx + self.card_w and wy <= py <= wy + self.card_h:
                under = self.winfo_containing(px, py)
                if under is self or under in (self._link_btn, self._mp3_btn, self._mp4_btn):
                    return
        except Exception:
            pass
        self._hovered = False
        self.itemconfig(self._bg_item, image=self._bg_normal)
        for b in (self._link_btn, self._mp3_btn, self._mp4_btn):
            b.set_backdrop_grad(self._btn_slice_normal)
        self._hide_play_overlay()

    def _on_thumb_enter(self, _e=None):
        self.config(cursor="hand2")
        if self._play_item is None:
            overlay = self.app.renderer.play_overlay(size=self.app._px(46))
            self._play_ref = overlay
            cx = self.pad + self.tw // 2
            cy = self.pad + self.th // 2
            self._play_item = self.create_image(cx, cy, anchor="center",
                                                image=overlay, tags="thumb")

    def _on_thumb_leave(self, _e=None):
        try:
            px, py = _safe_pointer_xy(self)
            tx = self.winfo_rootx() + self.pad
            ty = self.winfo_rooty() + self.pad
            if px is not None and tx <= px <= tx + self.tw and ty <= py <= ty + self.th:
                return
        except Exception:
            pass
        self.config(cursor="")
        self._hide_play_overlay()

    def _hide_play_overlay(self):
        if self._play_item is not None:
            self.delete(self._play_item)
            self._play_item = None

    def _on_ch_enter(self, _e=None):
        self.config(cursor="hand2")
        self.itemconfig(self._ch_item, fill=CLR_CHANNEL_H, font=self.app.font_channel_u)

    def _on_ch_leave(self, _e=None):
        self.config(cursor="")
        self.itemconfig(self._ch_item, fill=CLR_CHANNEL, font=self.app.font_channel)

    def _on_play_click(self, _e=None):
        self.app._show_play_quality_popup(self._url, anchor=self)


# ══════════════════════════════════════════════════════════════════════════════
# Settings, History, About & Utility Dialogs
# ══════════════════════════════════════════════════════════════════════════════

class GlassFolderDialog(tk.Toplevel):
    """Custom Obsidian Glass download folder picker dialog with themed folder icons."""

    def __init__(self, app, initialdir=None):
        super().__init__(app)
        self.app              = app
        self.result           = None
        self._show_hidden     = False
        self._entries         = []
        self._empty_list      = False
        self._new_bar_visible = False

        self._selected_idx    = None
        self._hover_idx       = None
        self._row_items       = []
        self._hover_rect      = None
        self._select_rect     = None
        self._hover_chev      = None
        self._select_chev     = None
        px                    = app._px
        self._px              = px
        self._sidebar_items   = []
        self._list_pad_y      = px(6)

        self._list_font       = tkfont.Font(family=app.ui_font, size=10)
        self._list_font_bold  = tkfont.Font(family=app.ui_font, size=10, weight="bold")
        self._row_h           = max(px(32), self._list_font.metrics("linespace") + px(14))

        ico_w, ico_h          = px(22), px(18)
        self._ico_x           = px(16)
        self._txt_x           = self._ico_x + ico_w + px(10)

        # Themed Obsidian Glass folder icons (cached in GlassRenderer, High-DPI)
        self._ico_normal   = app.renderer.folder_icon(ico_w, ico_h, "normal")
        self._ico_hover    = app.renderer.folder_icon(ico_w, ico_h, "hover")
        self._ico_selected = app.renderer.folder_icon(ico_w, ico_h, "selected")
        self._ico_muted    = app.renderer.folder_icon(px(34), px(28), "muted")
        self._ico_side_n   = app.renderer.folder_icon(px(18), px(15), "normal")
        self._ico_side_h   = app.renderer.folder_icon(px(18), px(15), "hover")
        self._ico_side_s   = app.renderer.folder_icon(px(18), px(15), "selected")

        start_dir = initialdir if (initialdir and os.path.isdir(initialdir)) else os.path.expanduser("~")
        self._current_dir   = os.path.normpath(os.path.abspath(start_dir))
        self._selected_path = self._current_dir

        self.withdraw()
        self.title("Select Download Folder")
        self.configure(bg=BG_APP)
        self.transient(app)
        sw, sh = app.winfo_screenwidth(), app.winfo_screenheight()
        min_w = min(sw - 40, px(640))
        min_h = min(sh - 60, px(440))
        self.minsize(min_w, min_h)
        self.protocol("WM_DELETE_WINDOW", self._cancel)
        if getattr(app, "_icon_ref", None):
            try:
                self.iconphoto(False, app._icon_ref)
            except Exception:
                pass

        self._build_ui()
        self._navigate(self._current_dir)

        W = max(min_w, min(sw - 40, px(740)))
        H = max(min_h, min(sh - 60, px(500)))
        self.update_idletasks()
        win_x = app.winfo_x() + (app.winfo_width() - W) // 2
        win_y = app.winfo_y() + (app.winfo_height() - H) // 2
        win_x, win_y = _clamp_popup_xy(app, win_x, win_y, W, H)
        self.geometry(f"{W}x{H}+{win_x}+{win_y}")

        self.bind("<Escape>",    self._on_escape)
        self.bind("<BackSpace>", self._on_backspace)
        self.bind("<Up>",        lambda _e: self._move_selection(-1))
        self.bind("<Down>",      lambda _e: self._move_selection(+1))
        self.bind("<Home>",      lambda _e: self._jump_selection(0))
        self.bind("<End>",       lambda _e: self._jump_selection(len(self._entries) - 1))
        self.bind("<Prior>",     lambda _e: self._move_selection(-8))
        self.bind("<Next>",      lambda _e: self._move_selection(+8))
        self.bind("<Return>",    self._on_global_return)
        self.bind("<KeyPress>",  self._on_type_ahead)

        _apply_windows_dark_titlebar(self)
        self.deiconify()
        try:
            self.wait_visibility()
        except Exception:
            pass
        self._safe_grab_set()
        self.focus_force()
        self._list_canvas.focus_set()
        self.wait_window(self)

    def _bind_entry_menu(self, entry):
        menu = tk.Menu(
            entry, tearoff=0,
            bg=CLR_POPUP_BG, fg=CLR_TEXT,
            activebackground=CLR_POPUP_HOVER,
            activeforeground=CLR_ACCENT,
            font=(self.app.ui_font, 9),
            relief="flat", bd=1,
        )

        def _copy():
            try:
                self.app._copy_to_clipboard(entry.selection_get())
            except Exception:
                pass

        def _paste():
            entry.focus_force()
            try:
                txt = self.clipboard_get().replace("\r\n", " ").replace("\n", " ").replace("\r", " ")
                try:
                    entry.delete("sel.first", "sel.last")
                except Exception:
                    pass
                entry.insert("insert", txt)
            except Exception:
                pass

        def _cut():
            try:
                self.app._copy_to_clipboard(entry.selection_get())
                entry.delete("sel.first", "sel.last")
            except Exception:
                pass

        def _sel_all():
            entry.focus_force()
            entry.select_range(0, "end")
            entry.icursor("end")

        menu.add_command(label="Copy",       command=_copy)
        menu.add_command(label="Paste",      command=_paste)
        menu.add_command(label="Cut",        command=_cut)
        menu.add_separator()
        menu.add_command(label="Select All", command=_sel_all)

        def _popup(e):
            entry.focus_set()
            try:
                menu.tk_popup(e.x_root, e.y_root)
            finally:
                try:
                    menu.grab_release()
                except Exception:
                    pass
                if self.winfo_exists():
                    try:
                        self.grab_set()
                    except Exception:
                        pass

        entry.bind("<Button-3>", _popup)
        if IS_MAC:
            entry.bind("<Button-2>", _popup)

    def _build_ui(self):
        px = self._px
        f8_bold = tkfont.Font(family=self.app.ui_font, size=8, weight="bold")
        f9_bold = tkfont.Font(family=self.app.ui_font, size=9, weight="bold")
        nav_btn_h = max(px(30), f8_bold.metrics("linespace") + px(14))
        nav_btn_r = max(7, px(8))
        new_btn_h = max(px(26), f8_bold.metrics("linespace") + px(10))
        new_btn_r = max(6, px(7))

        # ── Header Bar ───────────────────────────────────────────────────────
        hdr_h = max(px(58), (self.app._topbar_icon.height() + px(22)) if self.app._topbar_icon else px(58))
        header = GradientBar(
            self, self.app.renderer, height=hdr_h,
            top_hex=BAR1_TOP, bot_hex=BAR1_BOT,
            top_line="#364054", bot_line="#262d3d", glow=True,
        )
        header.pack(fill="x")

        tx = px(20)
        if self.app._topbar_icon:
            header.create_image(px(18), hdr_h // 2, anchor="w", image=self.app._topbar_icon)
            tx = px(18) + self.app._topbar_icon.width() + px(10)
        header.create_text(
            tx, int(round(hdr_h * 0.36)), text="Select Download Folder",
            fill="#ffffff", font=(self.app.ui_font, 11, "bold"), anchor="w",
        )
        header.create_text(
            tx, int(round(hdr_h * 0.69)), text="Destination for MP4 / MP3 downloads",
            fill=CLR_ACCENT, font=(self.app.ui_font, 8, "bold"), anchor="w",
        )

        # ── Navigation & Path Bar ────────────────────────────────────────────
        nav = tk.Frame(self, bg=BG_APP, padx=px(16), pady=px(10))
        nav.pack(fill="x")

        up_w = max(px(72), f8_bold.measure("↑ Up") + px(22))
        self._up_btn = GlassButton(
            nav, self.app.renderer, text="↑ Up",
            command=self._go_up, width=up_w, height=nav_btn_h, radius=nav_btn_r,
            style="glass", font=f8_bold,
            bg_hex=BG_APP,
        )
        self._up_btn.pack(side="left", padx=(0, px(8)))

        path_wrap = tk.Frame(
            nav, bg="#11141c",
            highlightbackground="#2c3447", highlightcolor=CLR_ACCENT,
            highlightthickness=1, padx=px(8), pady=px(4),
        )
        path_wrap.pack(side="left", fill="x", expand=True, padx=(0, px(8)))

        tk.Label(
            path_wrap, image=self._ico_side_n, bg="#11141c", bd=0,
        ).pack(side="left", padx=(0, px(6)))

        self._path_var = tk.StringVar(value=self._current_dir)
        self._path_entry = tk.Entry(
            path_wrap,
            textvariable=self._path_var,
            font=(self.app.ui_font, 9),
            bg="#11141c", fg=CLR_TEXT,
            insertbackground=CLR_ACCENT,
            selectbackground="#295957", selectforeground="#ffffff",
            relief="flat", bd=0, highlightthickness=0,
        )
        self._path_entry.pack(side="left", fill="x", expand=True)
        self._path_entry.bind("<Return>", self._on_path_return)
        self._bind_entry_menu(self._path_entry)

        new_w = max(px(72), f8_bold.measure("+ New") + px(22))
        self._new_btn = GlassButton(
            nav, self.app.renderer, text="+ New",
            command=self._toggle_new_bar, width=new_w, height=nav_btn_h, radius=nav_btn_r,
            style="subtle", font=f8_bold,
            bg_hex=BG_APP,
        )
        self._new_btn.pack(side="left", padx=(0, px(6)))

        hid_w = max(px(68), f8_bold.measure("Hidden") + px(22))
        self._hidden_btn = GlassButton(
            nav, self.app.renderer, text="Hidden",
            command=self._toggle_hidden, width=hid_w, height=nav_btn_h, radius=nav_btn_r,
            style="subtle", font=f8_bold,
            bg_hex=BG_APP,
        )
        self._hidden_btn.pack(side="left")

        # ── Inline New Folder Creation Bar (hidden initially) ───────────────
        self._new_bar = tk.Frame(
            self, bg="#141821",
            highlightbackground="#2e3a4d", highlightthickness=1,
            padx=px(12), pady=px(7),
        )
        tk.Label(
            self._new_bar, text="New folder:",
            bg="#141821", fg=CLR_SUBTEXT,
            font=f8_bold,
        ).pack(side="left", padx=(0, px(8)))

        self._new_var = tk.StringVar()
        self._new_entry = tk.Entry(
            self._new_bar, textvariable=self._new_var,
            font=(self.app.ui_font, 9),
            bg="#0d1017", fg=CLR_TEXT,
            insertbackground=CLR_ACCENT,
            selectbackground="#295957", selectforeground="#ffffff",
            relief="flat", bd=0,
            highlightbackground="#283042", highlightcolor=CLR_ACCENT,
            highlightthickness=1,
        )
        self._new_entry.pack(side="left", fill="x", expand=True, padx=(0, px(8)), ipady=px(3))
        self._new_entry.bind("<Return>", self._on_new_return)
        self._bind_entry_menu(self._new_entry)

        create_w = max(px(92), f8_bold.measure("Create") + px(24))
        GlassButton(
            self._new_bar, self.app.renderer, text="Create",
            command=self._create_new_folder, width=create_w, height=new_btn_h, radius=new_btn_r,
            style="accent", font=f8_bold,
            bg_hex="#141821",
        ).pack(side="left", padx=(0, px(6)))

        GlassButton(
            self._new_bar, self.app.renderer, text="✕",
            command=self._hide_new_bar, width=max(px(28), new_btn_h), height=new_btn_h, radius=new_btn_r,
            style="subtle", font=f8_bold,
            bg_hex="#141821",
        ).pack(side="left")

        # ── Main Body: Sidebar + Folder List (Canvas with Glass Folder Icons) ─
        self._body = tk.Frame(self, bg=BG_APP, padx=px(16))
        self._body.pack(fill="both", expand=True)

        sidebar_wrap = tk.Frame(
            self._body, bg="#11141c", width=px(172),
            highlightbackground="#252c3b", highlightthickness=1,
        )
        sidebar_wrap.pack(side="left", fill="y", padx=(0, px(10)))
        sidebar_wrap.pack_propagate(False)

        sb_canvas = tk.Canvas(
            sidebar_wrap, bg="#11141c", highlightthickness=0, bd=0, yscrollincrement=14,
        )
        sb_canvas.pack(fill="both", expand=True)
        sidebar = tk.Frame(sb_canvas, bg="#11141c", padx=px(8), pady=px(8))
        sb_win = sb_canvas.create_window((0, 0), window=sidebar, anchor="nw")
        sidebar.bind(
            "<Configure>",
            lambda _e: sb_canvas.configure(scrollregion=sb_canvas.bbox("all")),
        )
        sb_canvas.bind(
            "<Configure>",
            lambda e: sb_canvas.itemconfig(sb_win, width=e.width),
        )

        def _sb_scroll(units):
            top, bot = sb_canvas.yview()
            if top <= 0.0 and bot >= 1.0:
                return
            sb_canvas.yview_scroll(units, "units")

        def _sb_wheel(e):
            if e.delta:
                step = -1 if e.delta > 0 else 1
                _sb_scroll(step * 2)
            return "break"

        def _bind_sb_wheel(w):
            w.bind("<MouseWheel>", _sb_wheel, add="+")
            w.bind("<Button-4>", lambda _e: (_sb_scroll(-2), "break")[1], add="+")
            w.bind("<Button-5>", lambda _e: (_sb_scroll(+2), "break")[1], add="+")

        _bind_sb_wheel(sb_canvas)
        _bind_sb_wheel(sidebar)

        tk.Label(
            sidebar, text="QUICK ACCESS",
            bg="#11141c", fg=CLR_MUTED,
            font=(self.app.ui_font, 7, "bold"), anchor="w",
        ).pack(fill="x", padx=4, pady=(0, 6))

        home = os.path.expanduser("~")
        places = [
            ("Home",      home),
            ("Downloads", os.path.join(home, "Downloads")),
            ("Desktop",   os.path.join(home, "Desktop")),
            ("Documents", os.path.join(home, "Documents")),
            ("Music",     os.path.join(home, "Music")),
            ("Videos",    os.path.join(home, "Videos")),
        ]
        for label, path in places:
            if os.path.isdir(path):
                self._add_sidebar_item(sidebar, label, path, is_folder=True)

        drives = self._get_drives()
        if drives:
            tk.Frame(sidebar, height=1, bg="#222836").pack(fill="x", pady=8)
            tk.Label(
                sidebar, text="DRIVES" if IS_WINDOWS else "SYSTEM",
                bg="#11141c", fg=CLR_MUTED,
                font=(self.app.ui_font, 7, "bold"), anchor="w",
            ).pack(fill="x", padx=4, pady=(0, 6))
            for label, path in drives:
                self._add_sidebar_item(sidebar, label, path, is_folder=False)

        for child in sidebar.winfo_children():
            _bind_sb_wheel(child)
            for grand in child.winfo_children():
                _bind_sb_wheel(grand)

        list_panel = tk.Frame(
            self._body, bg="#11141c",
            highlightbackground="#252c3b", highlightthickness=1,
        )
        list_panel.pack(side="left", fill="both", expand=True)

        self._list_canvas = tk.Canvas(
            list_panel,
            bg="#11141c",
            highlightthickness=0,
            bd=0,
            takefocus=1,
            yscrollincrement=16,
        )
        self._lscroll = GlassScrollbar(list_panel, command=self._list_canvas.yview, width=max(8, px(10)))
        self._lscroll.configure(bg="#11141c")
        self._list_canvas.configure(yscrollcommand=self._lscroll.set)

        self._lscroll.pack(side="right", fill="y", padx=(0, 2), pady=3)
        self._list_canvas.pack(side="left", fill="both", expand=True, padx=(2, 0), pady=2)

        self._list_canvas.bind("<Configure>",       self._on_canvas_configure)
        self._list_canvas.bind("<Motion>",          self._on_canvas_motion)
        self._list_canvas.bind("<Leave>",           self._on_canvas_leave)
        self._list_canvas.bind("<Button-1>",        self._on_canvas_click)
        self._list_canvas.bind("<Double-Button-1>", self._on_canvas_double_click)
        self._list_canvas.bind("<MouseWheel>",      self._on_list_wheel)
        self._list_canvas.bind("<Button-4>",        lambda _e: self._scroll_list(-3))
        self._list_canvas.bind("<Button-5>",        lambda _e: self._scroll_list(+3))

        # ── Footer: Selected Path + Buttons ─────────────────────────────────
        footer = tk.Frame(self, bg=BG_APP, padx=px(16), pady=px(12))
        footer.pack(fill="x")

        info_col = tk.Frame(footer, bg=BG_APP)
        info_col.pack(side="left", fill="x", expand=True, padx=(0, px(12)))

        self._msg_lbl = tk.Label(
            info_col, text="Save to:",
            bg=BG_APP, fg=CLR_MUTED,
            font=f8_bold, anchor="w",
        )
        self._msg_lbl.pack(fill="x")

        target_row = tk.Frame(info_col, bg=BG_APP)
        target_row.pack(fill="x")

        tk.Label(
            target_row, image=self._ico_side_s, bg=BG_APP, bd=0,
        ).pack(side="left", padx=(0, px(6)))

        self._target_lbl = tk.Label(
            target_row, text=self._selected_path,
            bg=BG_APP, fg=CLR_ACCENT,
            font=(self.app.ui_font, 9), anchor="w",
        )
        self._target_lbl.pack(side="left", fill="x", expand=True)

        foot_btn_h = max(px(34), f9_bold.metrics("linespace") + px(14))
        foot_btn_r = max(8, px(9))
        ok_w       = max(px(140), f9_bold.measure("Select Folder") + px(28))
        cancel_w   = max(px(88),  f9_bold.measure("Cancel") + px(28))

        GlassButton(
            footer, self.app.renderer, text="Select Folder",
            command=self._confirm, width=ok_w, height=foot_btn_h, radius=foot_btn_r,
            style="accent", font=f9_bold,
            bg_hex=BG_APP,
        ).pack(side="right")

        GlassButton(
            footer, self.app.renderer, text="Cancel",
            command=self._cancel, width=cancel_w, height=foot_btn_h, radius=foot_btn_r,
            style="glass", font=f9_bold,
            bg_hex=BG_APP,
        ).pack(side="right", padx=(0, px(8)))

    def _add_sidebar_item(self, parent, text, path, is_folder=True):
        norm = os.path.normpath(os.path.abspath(path))
        if is_folder:
            lbl = tk.Label(
                parent, text=f"  {text}", image=self._ico_side_n, compound="left",
                bg="#11141c", fg=CLR_SUBTEXT,
                font=(self.app.ui_font, 9), anchor="w",
                padx=8, pady=5, cursor="hand2",
            )
        else:
            lbl = tk.Label(
                parent, text=text,
                bg="#11141c", fg=CLR_SUBTEXT,
                font=(self.app.ui_font, 9), anchor="w",
                padx=8, pady=5, cursor="hand2",
            )
        lbl.pack(fill="x", pady=1)

        item = {"lbl": lbl, "path": norm, "is_folder": is_folder}
        self._sidebar_items.append(item)

        def _enter(_e, it=item):
            if it["path"] != self._current_dir:
                it["lbl"].config(bg=CLR_POPUP_HOVER, fg=CLR_ACCENT)
                if it["is_folder"]:
                    it["lbl"].config(image=self._ico_side_h)

        def _leave(_e, it=item):
            self._style_sidebar_item(it)

        lbl.bind("<Enter>", _enter)
        lbl.bind("<Leave>", _leave)
        lbl.bind("<Button-1>", lambda _e, p=norm: self._navigate(p))

    def _style_sidebar_item(self, it):
        active = (it["path"] == self._current_dir)
        if active:
            it["lbl"].config(bg="#192e36", fg=CLR_ACCENT)
            if it["is_folder"]:
                it["lbl"].config(image=self._ico_side_s)
        else:
            it["lbl"].config(bg="#11141c", fg=CLR_SUBTEXT)
            if it["is_folder"]:
                it["lbl"].config(image=self._ico_side_n)

    def _refresh_sidebar_active(self):
        for it in self._sidebar_items:
            self._style_sidebar_item(it)

    @staticmethod
    def _get_drives():
        out = []
        if IS_WINDOWS:
            try:
                import ctypes
                mask = ctypes.windll.kernel32.GetLogicalDrives()
                for i in range(26):
                    if mask & (1 << i):
                        d = f"{chr(65 + i)}:\\"
                        out.append((f"◉  {d}", d))
            except Exception:
                for ch in "CDEFGHIJKLMNOPQRSTUVWXYZ":
                    d = f"{ch}:\\"
                    if os.path.exists(d):
                        out.append((f"◉  {d}", d))
        else:
            out.append(("◉  / (Root)", "/"))
            user = os.environ.get("USER") or os.path.basename(os.path.expanduser("~"))
            candidates = []
            if IS_MAC:
                candidates.append("/Volumes")
            else:
                if user:
                    user_run_media = os.path.join("/run/media", user)
                    if os.path.isdir(user_run_media):
                        candidates.append(user_run_media)
                    elif os.path.isdir("/run/media"):
                        candidates.append("/run/media")

                    user_media = os.path.join("/media", user)
                    if os.path.isdir(user_media):
                        candidates.append(user_media)
                    elif os.path.isdir("/media"):
                        candidates.append("/media")
                else:
                    candidates.extend(["/run/media", "/media"])
                candidates.extend(["/mnt", "/Volumes"])

            seen = {"/"}
            for mount_root in candidates:
                norm = os.path.normpath(mount_root)
                if norm not in seen and os.path.isdir(norm):
                    seen.add(norm)
                    out.append((f"◉  {norm}", norm))
        return out

    def _set_msg(self, text, error=False):
        self._msg_lbl.config(text=text, fg=CLR_DANGER if error else CLR_MUTED)

    def _update_target_label(self):
        shown = self._selected_path
        if len(shown) > 58:
            shown = "…" + shown[-57:]
        self._target_lbl.config(text=shown)

    # ── Canvas Folder List Rendering & Interaction ───────────────────────────

    def _canvas_inner_w(self):
        return max(260, self._list_canvas.winfo_width())

    def _row_bounds(self, idx):
        y0 = self._list_pad_y + idx * self._row_h
        return y0, y0 + self._row_h

    def _idx_at_canvas_y(self, cy):
        if self._empty_list or not self._entries:
            return None
        rel = cy - self._list_pad_y
        if rel < 0:
            return None
        idx = int(rel // self._row_h)
        return idx if 0 <= idx < len(self._entries) else None

    def _render_folder_list(self):
        c = self._list_canvas
        c.delete("all")
        self._row_items   = []
        self._hover_idx   = None
        self._selected_idx = None
        self._hover_rect  = None
        self._select_rect = None
        self._hover_chev  = None
        self._select_chev = None

        cw = self._canvas_inner_w()

        if not self._entries:
            self._empty_list = True
            cy = max(110, c.winfo_height() // 2 - 14)
            cx = cw // 2
            c.create_image(cx, cy - 18, anchor="center", image=self._ico_muted, tags="empty_state")
            c.create_text(
                cx, cy + 16, text="No subfolders in this location",
                fill=CLR_MUTED, font=(self.app.ui_font, 9), anchor="center", tags="empty_state",
            )
            c.configure(scrollregion=(0, 0, cw, max(200, c.winfo_height())))
            c.yview_moveto(0)
            return

        self._empty_list = False

        # Shared hover & selection rectangles (beneath icons/text)
        self._hover_rect = c.create_rectangle(
            0, 0, 0, 0, fill="#171f2c", outline="#2b384d", width=1, state="hidden",
        )
        self._select_rect = c.create_rectangle(
            0, 0, 0, 0, fill="#193038", outline="#49a69d", width=1, state="hidden",
        )
        self._hover_chev = c.create_text(
            0, 0, text="›", fill=CLR_SUBTEXT, font=(self.app.ui_font, 12, "bold"),
            anchor="e", state="hidden",
        )
        self._select_chev = c.create_text(
            0, 0, text="›", fill=CLR_ACCENT, font=(self.app.ui_font, 12, "bold"),
            anchor="e", state="hidden",
        )

        px = self._px
        max_name_w = max(px(80), cw - self._txt_x - px(34))
        for i, name in enumerate(self._entries):
            y0, y1 = self._row_bounds(i)
            ym = (y0 + y1) // 2
            ico_id = c.create_image(self._ico_x, ym, anchor="w", image=self._ico_normal)
            txt_id = c.create_text(
                self._txt_x, ym, text=self._clamp_folder_name(name, max_name_w), fill=CLR_TEXT,
                font=self._list_font, anchor="w",
            )
            self._row_items.append((ico_id, txt_id))

        total_h = self._list_pad_y * 2 + len(self._entries) * self._row_h
        c.configure(scrollregion=(0, 0, cw, max(total_h, c.winfo_height())))
        c.yview_moveto(0)

    def _update_row_visual(self, idx):
        if idx is None or idx < 0 or idx >= len(self._row_items):
            return
        c = self._list_canvas
        ico_id, txt_id = self._row_items[idx]
        if idx == self._selected_idx:
            c.itemconfig(ico_id, image=self._ico_selected)
            c.itemconfig(txt_id, fill=CLR_ACCENT, font=self._list_font_bold)
        elif idx == self._hover_idx:
            c.itemconfig(ico_id, image=self._ico_hover)
            c.itemconfig(txt_id, fill="#ffffff", font=self._list_font)
        else:
            c.itemconfig(ico_id, image=self._ico_normal)
            c.itemconfig(txt_id, fill=CLR_TEXT, font=self._list_font)

    def _position_highlight(self, rect_id, chev_id, idx):
        if rect_id is None:
            return
        c = self._list_canvas
        if idx is None or idx < 0 or idx >= len(self._entries):
            c.itemconfig(rect_id, state="hidden")
            if chev_id is not None:
                c.itemconfig(chev_id, state="hidden")
            return
        px = self._px
        cw = self._canvas_inner_w()
        y0, y1 = self._row_bounds(idx)
        c.coords(rect_id, px(6), y0 + 2, max(px(40), cw - px(6)), y1 - 2)
        c.itemconfig(rect_id, state="normal")
        if chev_id is not None:
            c.coords(chev_id, max(px(48), cw - px(16)), (y0 + y1) // 2)
            c.itemconfig(chev_id, state="normal")

    def _set_hover_idx(self, new_idx):
        if new_idx == self._hover_idx:
            return
        old = self._hover_idx
        self._hover_idx = new_idx
        if old is not None:
            self._update_row_visual(old)
        if new_idx is not None:
            self._update_row_visual(new_idx)
        show_hover = new_idx if (new_idx is not None and new_idx != self._selected_idx) else None
        self._position_highlight(self._hover_rect, self._hover_chev, show_hover)
        try:
            self._list_canvas.config(cursor="hand2" if new_idx is not None else "")
        except Exception:
            pass

    def _select_idx(self, new_idx, scroll_into_view=False):
        old = self._selected_idx
        if new_idx is not None and (new_idx < 0 or new_idx >= len(self._entries)):
            new_idx = None
        self._selected_idx = new_idx
        if old is not None:
            self._update_row_visual(old)
        if new_idx is not None:
            self._update_row_visual(new_idx)
        self._position_highlight(self._select_rect, self._select_chev, new_idx)

        show_hover = self._hover_idx if (self._hover_idx is not None and self._hover_idx != new_idx) else None
        self._position_highlight(self._hover_rect, self._hover_chev, show_hover)

        if new_idx is not None:
            self._selected_path = os.path.join(self._current_dir, self._entries[new_idx])
            self._set_msg("Selected folder (double-click or Enter to open):", error=False)
            if scroll_into_view:
                self._ensure_row_visible(new_idx)
        else:
            self._selected_path = self._current_dir
            self._set_msg("Save to:", error=False)
        self._update_target_label()

    def _ensure_row_visible(self, idx):
        c = self._list_canvas
        view_h = max(1, c.winfo_height())
        total_h = self._list_pad_y * 2 + len(self._entries) * self._row_h
        if total_h <= view_h:
            return
        y0, y1 = self._row_bounds(idx)
        top_y = c.canvasy(0)
        bot_y = top_y + view_h
        if y0 < top_y:
            c.yview_moveto(max(0.0, (y0 - self._list_pad_y) / total_h))
        elif y1 > bot_y:
            c.yview_moveto(min(1.0, (y1 + self._list_pad_y - view_h) / total_h))

    def _clamp_folder_name(self, name, max_w):
        if max_w <= 20 or self._list_font.measure(name) <= max_w:
            return name
        lo, hi = 1, len(name)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if self._list_font.measure(name[:mid].rstrip() + "…") <= max_w:
                lo = mid
            else:
                hi = mid - 1
        return name[:lo].rstrip() + "…"

    def _on_canvas_configure(self, event):
        c = self._list_canvas
        cw = max(260, event.width)
        if self._empty_list:
            cy = max(110, event.height // 2 - 14)
            cx = cw // 2
            items = c.find_withtag("empty_state")
            if len(items) >= 2:
                c.coords(items[0], cx, cy - 18)
                c.coords(items[1], cx, cy + 16)
            c.configure(scrollregion=(0, 0, cw, max(200, event.height)))
            return
        total_h = self._list_pad_y * 2 + len(self._entries) * self._row_h
        c.configure(scrollregion=(0, 0, cw, max(total_h, event.height)))
        max_name_w = max(self._px(80), cw - self._txt_x - self._px(34))
        for i, (_ico_id, txt_id) in enumerate(self._row_items):
            if i < len(self._entries):
                c.itemconfig(txt_id, text=self._clamp_folder_name(self._entries[i], max_name_w))
        if self._selected_idx is not None:
            self._position_highlight(self._select_rect, self._select_chev, self._selected_idx)
        if self._hover_idx is not None and self._hover_idx != self._selected_idx:
            self._position_highlight(self._hover_rect, self._hover_chev, self._hover_idx)

    def _on_canvas_motion(self, event):
        cy = self._list_canvas.canvasy(event.y)
        self._set_hover_idx(self._idx_at_canvas_y(cy))

    def _on_canvas_leave(self, _event=None):
        self._set_hover_idx(None)

    def _on_canvas_click(self, event):
        self._list_canvas.focus_set()
        cy = self._list_canvas.canvasy(event.y)
        idx = self._idx_at_canvas_y(cy)
        self._select_idx(idx, scroll_into_view=False)

    def _on_canvas_double_click(self, event):
        cy = self._list_canvas.canvasy(event.y)
        idx = self._idx_at_canvas_y(cy)
        if idx is not None and 0 <= idx < len(self._entries):
            self._navigate(os.path.join(self._current_dir, self._entries[idx]))

    def _scroll_list(self, units):
        top, bot = self._list_canvas.yview()
        if top <= 0.0 and bot >= 1.0:
            return "break"
        self._list_canvas.yview_scroll(units, "units")
        return "break"

    def _safe_grab_set(self, retries=3):
        if not self.winfo_exists():
            return
        try:
            self.grab_set()
        except tk.TclError:
            if retries > 0:
                self.after(35, lambda r=retries - 1: self._safe_grab_set(r))

    def _on_list_wheel(self, e):
        if e.delta:
            if IS_MAC:
                step = -1 if e.delta > 0 else 1
                return self._scroll_list(step * 2)
            now = time.monotonic()
            last_ts = getattr(self, "_wheel_last_ts", 0.0)
            accum = getattr(self, "_wheel_accum", 0.0)
            if now - last_ts > 0.25:
                accum = 0.0
            accum += e.delta
            self._wheel_last_ts = now
            if abs(accum) >= 120:
                notches = int(accum / 120)
                accum -= notches * 120
                self._wheel_accum = accum
                return self._scroll_list(-notches * 3)
            self._wheel_accum = accum
        return "break"

    def _move_selection(self, delta):
        if self.focus_get() in (self._path_entry, self._new_entry):
            return
        if not self._entries:
            return "break"
        if self._selected_idx is None:
            nxt = 0 if delta > 0 else len(self._entries) - 1
        else:
            nxt = max(0, min(len(self._entries) - 1, self._selected_idx + delta))
        self._select_idx(nxt, scroll_into_view=True)
        return "break"

    def _jump_selection(self, idx):
        if self.focus_get() in (self._path_entry, self._new_entry):
            return
        if not self._entries:
            return "break"
        self._select_idx(max(0, min(len(self._entries) - 1, idx)), scroll_into_view=True)
        return "break"

    def _on_type_ahead(self, event):
        mod_mask = (0x4 | 0x20000) if IS_WINDOWS else ((0x4 | 0x8 | 0x10) if IS_MAC else (0x4 | 0x8 | 0x80))
        if event.state & mod_mask:
            return
        if self.focus_get() in (self._path_entry, self._new_entry):
            return
        ch = (event.char or "").strip().casefold()
        if not ch or len(ch) != 1 or not ch.isalnum() or not self._entries:
            return
        start = (self._selected_idx + 1) if self._selected_idx is not None else 0
        n = len(self._entries)
        for off in range(n):
            idx = (start + off) % n
            if self._entries[idx].casefold().startswith(ch):
                self._select_idx(idx, scroll_into_view=True)
                return "break"

    def _on_global_return(self, _e=None):
        if self.focus_get() in (self._path_entry, self._new_entry):
            return
        if self._selected_idx is not None and 0 <= self._selected_idx < len(self._entries):
            self._navigate(os.path.join(self._current_dir, self._entries[self._selected_idx]))
            return "break"
        self._confirm()
        return "break"

    # ── Navigation & Actions ────────────────────────────────────────────────

    @staticmethod
    def _is_hidden_entry(entry):
        name = entry.name
        if name.startswith("."):
            return True
        if IS_WINDOWS:
            if name.lower() in ("$recycle.bin", "system volume information"):
                return True
            try:
                attrs = getattr(entry.stat(follow_symlinks=False), "st_file_attributes", 0)
                mask = (
                    getattr(stat, "FILE_ATTRIBUTE_HIDDEN", 0x2)
                    | getattr(stat, "FILE_ATTRIBUTE_SYSTEM", 0x4)
                )
                if attrs & mask:
                    return True
            except OSError:
                pass
        return False

    def _navigate(self, path):
        if IS_WINDOWS and re.fullmatch(r"[A-Za-z]:", path.strip()):
            path = path.strip() + "\\"
        target = os.path.normpath(os.path.abspath(path))
        try:
            items = []
            with os.scandir(target) as it:
                for entry in it:
                    if not self._show_hidden and self._is_hidden_entry(entry):
                        continue
                    try:
                        if entry.is_dir():
                            items.append(entry.name)
                    except OSError:
                        continue
            items.sort(key=lambda s: s.casefold())
        except OSError as e:
            self._set_msg(f"Permission denied: {e.strerror or e}", error=True)
            return

        self._current_dir   = target
        self._selected_path = target
        self._entries       = items
        self._path_var.set(target)
        self._set_msg("Save to:", error=False)
        self._update_target_label()
        self._refresh_sidebar_active()
        self._render_folder_list()

    def _go_up(self):
        parent = os.path.dirname(self._current_dir)
        if parent and parent != self._current_dir:
            self._navigate(parent)

    def _resolve_typed_dir(self, raw_path):
        raw = (raw_path or "").strip()
        if not raw:
            return ""
        raw = os.path.expandvars(raw)
        if IS_WINDOWS and re.fullmatch(r"[A-Za-z]:", raw):
            raw = raw + "\\"
        expanded = os.path.expanduser(raw)
        if not os.path.isabs(expanded):
            expanded = os.path.join(self._current_dir, expanded)
        return os.path.normpath(os.path.abspath(expanded))

    def _on_path_return(self, _e=None):
        cand = self._resolve_typed_dir(self._path_var.get())
        if not cand:
            return "break"
        if os.path.isdir(cand):
            self._navigate(cand)
            self._list_canvas.focus_set()
        else:
            self._set_msg("Folder not found.", error=True)
        return "break"

    def _on_new_return(self, _e=None):
        self._create_new_folder()
        return "break"

    def _toggle_hidden(self):
        self._show_hidden = not self._show_hidden
        self._hidden_btn.set_text("Hidden", fg=CLR_ACCENT if self._show_hidden else CLR_SUBTEXT)
        self._navigate(self._current_dir)

    def _toggle_new_bar(self):
        if self._new_bar_visible:
            self._hide_new_bar()
        else:
            self._new_var.set("")
            self._new_bar.pack(fill="x", padx=16, pady=(0, 8), before=self._body)
            self._new_bar_visible = True
            self._new_entry.focus_set()

    def _hide_new_bar(self):
        if self._new_bar_visible:
            self._new_bar.pack_forget()
            self._new_bar_visible = False
            self._list_canvas.focus_set()

    _WIN_RESERVED_NAMES = frozenset({
        "CON", "PRN", "AUX", "NUL",
        *(f"COM{i}" for i in range(1, 10)),
        *(f"LPT{i}" for i in range(1, 10)),
    })

    def _create_new_folder(self):
        name = self._new_var.get().strip()
        has_ctrl = any(ord(ch) < 32 for ch in name)
        win_base = name.split(".", 1)[0].rstrip(" ").upper()
        bad_win = IS_WINDOWS and (
            any(ch in name for ch in '<>:"|?*')
            or name.endswith((".", " "))
            or win_base in self._WIN_RESERVED_NAMES
        )
        if not name or name in (".", "..") or "/" in name or "\\" in name or has_ctrl or bad_win:
            self._set_msg("Invalid folder name.", error=True)
            return
        new_path = os.path.join(self._current_dir, name)
        try:
            os.makedirs(new_path, exist_ok=False)
        except FileExistsError:
            self._set_msg("A folder with this name already exists.", error=True)
            return
        except OSError as e:
            self._set_msg(f"Failed to create folder: {e.strerror or e}", error=True)
            return
        self._hide_new_bar()
        self._navigate(new_path)

    def _on_escape(self, _e=None):
        if self._new_bar_visible:
            self._hide_new_bar()
            return "break"
        self._cancel()
        return "break"

    def _on_backspace(self, _e=None):
        focused = self.focus_get()
        if focused in (self._path_entry, self._new_entry):
            return
        self._go_up()
        return "break"

    def _confirm(self):
        typed = (self._path_var.get() or "").strip() if hasattr(self, "_path_var") else ""
        if typed:
            expanded = self._resolve_typed_dir(typed)
            if expanded and os.path.normpath(expanded) != os.path.normpath(self._current_dir):
                if os.path.isdir(expanded):
                    if not _is_dir_writable(expanded):
                        messagebox.showwarning(
                            "Folder Not Writable",
                            f"This folder is not writable:\n{expanded}",
                            parent=self,
                        )
                        return
                    self.result = expanded
                    self._close()
                    return
                messagebox.showwarning(
                    "Invalid Path",
                    f"This folder does not exist:\n{expanded}",
                    parent=self,
                )
                return

        target = self._selected_path if os.path.isdir(self._selected_path) else self._current_dir
        if os.path.isdir(target):
            if not _is_dir_writable(target):
                messagebox.showwarning(
                    "Folder Not Writable",
                    f"This folder is not writable:\n{target}",
                    parent=self,
                )
                return
            self.result = target
        self._close()

    def _cancel(self):
        self.result = None
        self._close()

    def _close(self):
        try:
            self.grab_release()
        except Exception:
            pass
        self.destroy()

class GlassDonateDialog(tk.Toplevel):
    """Custom Obsidian Glass support dialog matching the Save dialog theme and colors."""

    def __init__(self, app, parent=None, donate_url=""):
        owner = parent if (parent is not None and parent.winfo_exists()) else app
        super().__init__(owner)
        self.app         = app
        self._owner      = owner
        self._donate_url = (donate_url or "").strip()
        px               = app._px
        self._px         = px

        self.withdraw()
        self.title("Support JKT FreePlayer")
        self.configure(bg=BG_APP)
        self.resizable(False, False)
        self.transient(owner)
        self.protocol("WM_DELETE_WINDOW", self._close)

        if getattr(app, "_icon_ref", None):
            try:
                self.iconphoto(False, app._icon_ref)
            except Exception:
                pass

        self._build_ui()

        sw, sh = app.winfo_screenwidth(), app.winfo_screenheight()
        self.update_idletasks()
        W = min(sw - 40, max(px(470), self.winfo_reqwidth()))
        H = min(sh - 60, max(px(270), self.winfo_reqheight()) + 24)
        win_x = owner.winfo_x() + (owner.winfo_width() - W) // 2
        win_y = owner.winfo_y() + (owner.winfo_height() - H) // 2
        win_x, win_y = _clamp_popup_xy(owner, win_x, win_y, W, H)
        self.geometry(f"{W}x{H}+{win_x}+{win_y}")

        self.bind("<Escape>", lambda _e: self._close())
        if self._donate_url:
            self.bind("<Return>", lambda _e: self._open_link())
        else:
            self.bind("<Return>", lambda _e: self._close())

        _apply_windows_dark_titlebar(self)
        self.deiconify()
        try:
            self.wait_visibility()
        except Exception:
            pass
        self._safe_grab_set()
        self.focus_force()

    def _safe_grab_set(self, retries=3):
        if not self.winfo_exists():
            return
        try:
            self.grab_set()
        except tk.TclError:
            if retries > 0:
                self.after(35, lambda r=retries - 1: self._safe_grab_set(r))

    def _build_ui(self):
        px = self._px
        f8_bold = tkfont.Font(family=self.app.ui_font, size=8, weight="bold")
        f9_bold = tkfont.Font(family=self.app.ui_font, size=9, weight="bold")

        # ── Header Bar (same as Save dialog: BAR1_TOP -> BAR1_BOT + CLR_ACCENT) ──
        hdr_h = max(px(58), (self.app._topbar_icon.height() + px(22)) if self.app._topbar_icon else px(58))
        header = GradientBar(
            self, self.app.renderer, height=hdr_h,
            top_hex=BAR1_TOP, bot_hex=BAR1_BOT,
            top_line="#364054", bot_line="#262d3d", glow=True,
        )
        header.pack(fill="x")

        tx = px(20)
        if self.app._topbar_icon:
            header.create_image(px(18), hdr_h // 2, anchor="w", image=self.app._topbar_icon)
            tx = px(18) + self.app._topbar_icon.width() + px(10)
        header.create_text(
            tx, int(round(hdr_h * 0.36)), text="Support JKT FreePlayer",
            fill="#ffffff", font=(self.app.ui_font, 11, "bold"), anchor="w",
        )
        header.create_text(
            tx, int(round(hdr_h * 0.69)),
            text="Optional development support  ·  Obsidian Glass UI",
            fill=CLR_ACCENT, font=(self.app.ui_font, 8, "bold"), anchor="w",
        )

        # ── Main Body (same panels/colors as Save: #11141c & #141821) ────────
        body = tk.Frame(self, bg=BG_APP, padx=px(16), pady=px(12))
        body.pack(fill="both", expand=True)

        main_card = tk.Frame(
            body, bg="#11141c",
            highlightbackground="#252c3b", highlightthickness=1,
            padx=px(16), pady=px(14),
        )
        main_card.pack(fill="both", expand=True)

        tk.Label(
            main_card,
            text="Thank you for considering supporting JKT FreePlayer!",
            bg="#11141c", fg=CLR_TEXT,
            font=(self.app.ui_font, 10, "bold"),
            anchor="w", justify="left", wraplength=px(430),
        ).pack(fill="x", pady=(0, px(8)))

        if self._donate_url:
            tk.Label(
                main_card,
                text=(
                    "Your support helps maintain, improve, and keep new releases "
                    "of this application completely free."
                ),
                bg="#11141c", fg=CLR_SUBTEXT,
                font=(self.app.ui_font, 9),
                anchor="w", justify="left", wraplength=px(430),
            ).pack(fill="x", pady=(0, px(12)))

            url_box = tk.Frame(
                main_card, bg="#141821",
                highlightbackground="#2e3a4d", highlightthickness=1,
                padx=px(10), pady=px(8),
            )
            url_box.pack(fill="x")

            tk.Label(
                url_box, text="Support link:",
                bg="#141821", fg=CLR_MUTED,
                font=f8_bold, anchor="w",
            ).pack(fill="x", pady=(0, px(4)))

            url_row = tk.Frame(url_box, bg="#141821")
            url_row.pack(fill="x")

            url_pill = tk.Frame(
                url_row, bg="#11141c",
                highlightbackground="#2c3447", highlightthickness=1,
                padx=px(8), pady=px(5),
            )
            url_pill.pack(side="left", fill="x", expand=True, padx=(0, px(8)))

            tk.Label(
                url_pill, text=self._donate_url,
                bg="#11141c", fg=CLR_ACCENT,
                font=(self.app.ui_font, 9), anchor="w",
            ).pack(fill="x")

            self._copy_status_lbl = tk.Label(
                url_box, text="",
                bg="#141821", fg=CLR_ACCENT,
                font=(self.app.ui_font, 8), anchor="w",
            )

            copy_btn_h = max(px(28), f8_bold.metrics("linespace") + px(10))
            copy_btn_r = max(6, px(7))
            copy_w = max(px(86), f8_bold.measure("Copy") + px(20))
            GlassButton(
                url_row, self.app.renderer, text="Copy",
                command=self._copy_link, width=copy_w, height=copy_btn_h, radius=copy_btn_r,
                style="subtle", font=f8_bold,
                bg_hex="#141821",
            ).pack(side="right")
        else:
            tk.Label(
                main_card,
                text="The support page is not enabled yet and will be available soon.",
                bg="#11141c", fg=CLR_SUBTEXT,
                font=(self.app.ui_font, 9),
                anchor="w", justify="left", wraplength=px(430),
            ).pack(fill="x", pady=(0, px(12)))

            hint_box = tk.Frame(
                main_card, bg="#141821",
                highlightbackground="#2e3a4d", highlightthickness=1,
                padx=px(12), pady=px(9),
            )
            hint_box.pack(fill="x")

            tk.Label(
                hint_box, text="SETUP REQUIRED",
                bg="#141821", fg=CLR_ACCENT,
                font=(self.app.ui_font, 7, "bold"), anchor="w",
            ).pack(fill="x", pady=(0, px(3)))

            tk.Label(
                hint_box,
                text=(
                    "To enable it, set your URL in the DONATE_URL variable "
                    "at the top of the file."
                ),
                bg="#141821", fg=CLR_SUBTEXT,
                font=(self.app.ui_font, 8),
                anchor="w", justify="left", wraplength=px(410),
            ).pack(fill="x")

        # ── Footer: Status left + Buttons right (same as Save) ──────────────
        footer = tk.Frame(self, bg=BG_APP, padx=px(16), pady=px(12))
        footer.pack(fill="x")

        info_col = tk.Frame(footer, bg=BG_APP)
        info_col.pack(side="left", fill="x", expand=True, padx=(0, px(12)))

        tk.Label(
            info_col, text="JKT FreePlayer",
            bg=BG_APP, fg=CLR_MUTED,
            font=f8_bold, anchor="w",
        ).pack(fill="x")

        tk.Label(
            info_col, text=f"Version {__version__}  ·  PolyForm Noncommercial 1.0.0",
            bg=BG_APP, fg=CLR_ACCENT,
            font=(self.app.ui_font, 8), anchor="w",
        ).pack(fill="x")

        foot_btn_h = max(px(34), f9_bold.metrics("linespace") + px(14))
        foot_btn_r = max(8, px(9))

        if self._donate_url:
            open_w  = max(px(140), f9_bold.measure("Open Page") + px(28))
            close_w = max(px(92),  f9_bold.measure("Close") + px(28))

            GlassButton(
                footer, self.app.renderer, text="Open Page",
                command=self._open_link, width=open_w, height=foot_btn_h, radius=foot_btn_r,
                style="accent", font=f9_bold,
                bg_hex=BG_APP,
            ).pack(side="right")

            GlassButton(
                footer, self.app.renderer, text="Close",
                command=self._close, width=close_w, height=foot_btn_h, radius=foot_btn_r,
                style="glass", font=f9_bold,
                bg_hex=BG_APP,
            ).pack(side="right", padx=(0, px(8)))
        else:
            ok_w = max(px(116), f9_bold.measure("OK") + px(32))
            GlassButton(
                footer, self.app.renderer, text="OK",
                command=self._close, width=ok_w, height=foot_btn_h, radius=foot_btn_r,
                style="accent", font=f9_bold,
                bg_hex=BG_APP,
            ).pack(side="right")

    def _copy_link(self):
        if not self._donate_url:
            return
        self.app._copy_to_clipboard(self._donate_url)
        if getattr(self, "_copy_status_lbl", None) and self._copy_status_lbl.winfo_exists():
            self._copy_status_lbl.config(text="✓ Link copied to clipboard.")
            self._copy_status_lbl.pack(fill="x", pady=(self._px(4), 0))

    def _open_link(self):
        url = self._donate_url
        self._close()
        if url:
            _open_url(url)

    def _close(self):
        try:
            self.grab_release()
        except Exception:
            pass
        self.destroy()


# ══════════════════════════════════════════════════════════════════════════════
# Media Playback Pipeline & PlaybackMixin
# ══════════════════════════════════════════════════════════════════════════════

def last_error_line(log_text: str) -> str:
    """Extracts the most informative error line from yt-dlp / mpv stderr output."""
    lines = [_strip_ansi(l).strip() for l in (log_text or "").splitlines() if l.strip()]
    generic_tails = (
        "no video or audio streams selected",
        "exiting... (errors when loading file)",
    )
    for l in reversed(lines):
        low = l.lower()
        if any(g in low for g in generic_tails):
            continue
        if any(tok in low for tok in ("error:", "http error", "failed to open", "unable to")):
            return l
    for l in reversed(lines):
        if "error:" in l.lower():
            return l
    return lines[-1] if lines else "playback error"


class PlaybackMixin:
    """Mixin providing 3-tier resilient playback (direct dual-stream -> muxed -> yt-dlp pipe)."""

    @staticmethod
    def _build_play_format_selectors(quality):
        """Returns (primary_fmt, muxed_fmt) excluding unplayable storyboards (mhtml) & raw DASH segments."""
        if quality is None:
            primary_fmt = (
                "bestvideo[vcodec!=none][ext!=mhtml][protocol!=http_dash_segments]"
                "+bestaudio[acodec!=none][protocol!=http_dash_segments]/"
                "best[vcodec!=none][acodec!=none][ext!=mhtml][protocol!=http_dash_segments]/"
                "bestvideo[vcodec!=none][ext!=mhtml]+bestaudio[acodec!=none]/"
                "best[vcodec!=none][ext!=mhtml]/best"
            )
            muxed_fmt = (
                "best[vcodec!=none][acodec!=none][ext!=mhtml][protocol!=http_dash_segments]/"
                "best[vcodec!=none][acodec!=none][ext!=mhtml]/"
                "best[vcodec!=none][ext!=mhtml]/best"
            )
        else:
            primary_fmt = (
                f"bestvideo[height<={quality}][vcodec!=none][ext!=mhtml][protocol!=http_dash_segments]"
                f"+bestaudio[acodec!=none][protocol!=http_dash_segments]/"
                f"best[height<={quality}][vcodec!=none][acodec!=none][ext!=mhtml][protocol!=http_dash_segments]/"
                f"bestvideo[height<={quality}][vcodec!=none][ext!=mhtml]+bestaudio[acodec!=none]/"
                f"best[height<={quality}][vcodec!=none][ext!=mhtml]/"
                f"best[vcodec!=none][ext!=mhtml]/best"
            )
            muxed_fmt = (
                f"best[height<={quality}][vcodec!=none][acodec!=none][ext!=mhtml][protocol!=http_dash_segments]/"
                f"best[height<={quality}][vcodec!=none][acodec!=none][ext!=mhtml]/"
                f"best[vcodec!=none][acodec!=none][ext!=mhtml][protocol!=http_dash_segments]/"
                f"best[vcodec!=none][ext!=mhtml]/best"
            )
        return primary_fmt, muxed_fmt

    @staticmethod
    def _is_direct_playable_fmt(fmt):
        """Checks whether a yt-dlp format dict exposes a direct HTTP(S)/HLS stream playable by mpv."""
        if not isinstance(fmt, dict):
            return False
        u = (fmt.get("url") or "").strip()
        if not u.startswith(("http://", "https://")):
            return False
        ext = (fmt.get("ext") or "").strip().lower()
        proto = (fmt.get("protocol") or "").strip().lower()
        note = (fmt.get("format_note") or "").strip().lower()
        if ext == "mhtml" or proto in ("mhtml", "http_dash_segments") or "storyboard" in note:
            return False
        vcodec = (fmt.get("vcodec") or "").strip().lower()
        acodec = (fmt.get("acodec") or "").strip().lower()
        if vcodec == "none" and acodec == "none":
            return False
        return True

    @classmethod
    def _extract_stream_info_from_json(cls, info, max_height=None):
        """Extracts playable video/audio URLs, title, and HTTP headers from yt-dlp --dump-single-json output."""
        if not isinstance(info, dict):
            return None
        if info.get("_type") == "playlist" and isinstance(info.get("entries"), list):
            first = next((e for e in info["entries"] if isinstance(e, dict)), None)
            if first is not None:
                info = first

        title = (info.get("title") or "").strip()
        is_live = bool(info.get("is_live"))
        base_headers = dict(info.get("http_headers") or {})
        base_cookies = (info.get("cookies") or "").strip()

        video_fmt = None
        audio_fmt = None

        req = info.get("requested_formats")
        if isinstance(req, list) and req:
            playable_req = [f for f in req if cls._is_direct_playable_fmt(f)]
            for f in playable_req:
                vc = (f.get("vcodec") or "").strip().lower()
                if vc not in ("", "none") and video_fmt is None:
                    video_fmt = f
            if video_fmt is None and playable_req:
                video_fmt = playable_req[0]
            if video_fmt is not None:
                for f in playable_req:
                    if f is video_fmt:
                        continue
                    ac = (f.get("acodec") or "").strip().lower()
                    if ac not in ("", "none"):
                        audio_fmt = f
                        break

        if video_fmt is None and cls._is_direct_playable_fmt(info):
            video_fmt = info

        if video_fmt is None:
            formats = info.get("formats")
            if isinstance(formats, list):
                playable_all = [f for f in formats if cls._is_direct_playable_fmt(f)]
                if max_height is not None:
                    capped = [
                        f for f in playable_all
                        if not isinstance(f.get("height"), (int, float)) or f["height"] <= max_height
                    ]
                    if capped:
                        playable_all = capped
                # Prefer muxed video+audio, then video-only, then audio-only
                for f in reversed(playable_all):
                    vc = (f.get("vcodec") or "").strip().lower()
                    ac = (f.get("acodec") or "").strip().lower()
                    if vc not in ("", "none") and ac not in ("", "none"):
                        video_fmt = f
                        break
                if video_fmt is None:
                    for f in reversed(playable_all):
                        vc = (f.get("vcodec") or "").strip().lower()
                        if vc not in ("", "none"):
                            video_fmt = f
                            break
                    if video_fmt is not None:
                        for f in reversed(playable_all):
                            if f is video_fmt:
                                continue
                            ac = (f.get("acodec") or "").strip().lower()
                            vc = (f.get("vcodec") or "").strip().lower()
                            if ac not in ("", "none") and vc == "none":
                                audio_fmt = f
                                break
                if video_fmt is None and playable_all:
                    video_fmt = playable_all[-1]

        if video_fmt is None:
            return None

        headers = dict(base_headers)
        if audio_fmt and isinstance(audio_fmt.get("http_headers"), dict):
            headers.update(audio_fmt["http_headers"])
        if isinstance(video_fmt.get("http_headers"), dict):
            headers.update(video_fmt["http_headers"])

        cookies = (
            (video_fmt.get("cookies") or "").strip()
            or ((audio_fmt.get("cookies") or "").strip() if audio_fmt else "")
            or base_cookies
        )

        return {
            "video_url": (video_fmt.get("url") or "").strip(),
            "audio_url": (audio_fmt.get("url") or "").strip() if audio_fmt else None,
            "title": title,
            "headers": headers,
            "cookies": cookies,
            "is_live": is_live,
            "is_dual": bool(audio_fmt),
        }

    def _resolve_play_streams(self, ytdlp, deno, ffmpeg, url, fmt_selector, timeout=45, max_height=None):
        """Resolves direct playable stream URL(s) via our own yt-dlp + Deno (identical to download path)."""
        ytdlp_env = _clean_system_env((deno, ytdlp, ffmpeg), for_tool=ytdlp)
        ff_args = ["--ffmpeg-location", os.path.dirname(os.path.abspath(ffmpeg))] if ffmpeg else []
        deno_args = _ytdlp_deno_args(ytdlp, deno)
        cmd = [
            ytdlp,
            "--no-playlist",
            "--no-colors",
            "--no-warnings",
            "--dump-single-json",
            "-f", fmt_selector,
            *ff_args,
            *deno_args,
            "--",
            url,
        ]
        try:
            with _YtdlpUse():
                if self._closing:
                    return None, "cancelled"
                r = _run_capture(cmd, timeout=timeout, env=ytdlp_env)
        except subprocess.TimeoutExpired:
            return None, "yt-dlp stream resolve timed out"
        except Exception as exc:
            return None, _strip_ansi(str(exc))

        stdout = (r.stdout or "").strip()
        stderr = (r.stderr or "").strip()
        if r.returncode != 0 or not stdout:
            err = last_error_line(stderr or stdout) or f"yt-dlp exited (code {r.returncode})"
            return None, err

        info = None
        try:
            info = json.loads(stdout)
        except Exception:
            for line in reversed(stdout.splitlines()):
                line = line.strip()
                if line.startswith("{") and line.endswith("}"):
                    try:
                        info = json.loads(line)
                        break
                    except Exception:
                        continue

        if not isinstance(info, dict):
            return None, "invalid yt-dlp stream metadata"

        stream_info = self._extract_stream_info_from_json(info, max_height=max_height)
        if not stream_info or not stream_info.get("video_url"):
            return None, "no playable video/audio stream returned"
        return stream_info, ""

    def _build_mpv_direct_cmd(self, stream_info):
        """Builds a portable mpv command (--ytdl=no) compatible with Windows, Linux (Native/AppImage/Flatpak) & macOS."""
        cmd = [
            self.mpv,
            "--ytdl=no",
            "--msg-level=all=error",
            "--force-window=immediate",
            "--keep-open=yes",
            "--vid=auto",
            "--aid=auto",
        ]
        title = (stream_info.get("title") or "").replace("\r", " ").replace("\n", " ").strip()
        if title:
            cmd.append(f"--force-media-title={title}")

        headers = dict(stream_info.get("headers") or {})
        ua = None
        ref = None
        extra_headers = []
        for k, v in headers.items():
            if not k or v is None:
                continue
            k_clean = str(k).replace("\r", "").replace("\n", "").strip()
            v_clean = str(v).replace("\r", "").replace("\n", "").strip()
            if not k_clean or not v_clean:
                continue
            kl = k_clean.lower()
            if kl == "user-agent":
                ua = v_clean
            elif kl in ("referer", "referrer"):
                ref = v_clean
            elif kl in ("accept-encoding", "host", "range", "content-length", "connection"):
                continue
            else:
                extra_headers.append(f"{k_clean}: {v_clean}")

        cookies = (stream_info.get("cookies") or "").replace("\r", "").replace("\n", "").strip()
        if cookies and not any(h.lower().startswith("cookie:") for h in extra_headers):
            extra_headers.append(f"Cookie: {cookies}")

        if ua:
            cmd.append(f"--user-agent={ua}")
        if ref:
            cmd.append(f"--referrer={ref}")
        for hdr in extra_headers:
            cmd.append(f"--http-header-fields-append={hdr}")

        audio_url = stream_info.get("audio_url")
        if audio_url:
            cmd.append(f"--audio-file={audio_url}")

        cmd.extend([
            "--sub-auto=fuzzy",
            "--slang=el,en",
            "--",
            stream_info["video_url"],
        ])
        return cmd

    @staticmethod
    def _has_mpv_fatal_error(err_txt):
        low = (err_txt or "").lower()
        return any(
            tok in low
            for tok in (
                "no video or audio streams selected",
                "errors when loading file",
                "failed to open",
                "failed to recognize file format",
                "http error 403",
                "http error 404",
                "http error 410",
                "unable to open",
            )
        )

    def _run_mpv_instance(self, cmd, env, playing_status, stdin_source=None):
        """Launches mpv and monitors startup + playback completion.

        Returns (outcome, rc, err_txt) where outcome is:
          - "played"  : ran normally and finished/closed cleanly
          - "stopped" : user closed mpv cleanly during startup
          - "failed"  : startup or early playback error (eligible for fallback)
        """
        popen_kw = _subprocess_kwargs(new_group=not IS_WINDOWS)
        t_start = time.monotonic()
        proc = subprocess.Popen(
            cmd,
            stdin=stdin_source if stdin_source is not None else subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            env=env,
            **popen_kw,
        )
        _register_proc(proc)

        err_lines = deque(maxlen=80)
        err_lock = threading.Lock()

        def _drain_mpv_output(pipe):
            try:
                for raw in iter(pipe.readline, b""):
                    line = _strip_ansi(raw.decode("utf-8", errors="replace")).strip()
                    if line:
                        with err_lock:
                            err_lines.append(line)
            except Exception:
                pass
            finally:
                try:
                    pipe.close()
                except Exception:
                    pass

        reader_t = None
        try:
            if proc.stdout is not None:
                reader_t = threading.Thread(
                    target=_drain_mpv_output,
                    args=(proc.stdout,),
                    daemon=True,
                )
                reader_t.start()

            # Monitor startup (~6s; mark playing at ~2.5s if alive without errors)
            exited_rc = None
            marked_playing = False
            for step in range(30):
                if self._closing:
                    break
                time.sleep(0.2)
                rc = proc.poll()
                if rc is not None:
                    exited_rc = rc
                    break
                if step == 12 and not marked_playing:
                    with err_lock:
                        cur_err = "\n".join(err_lines)
                    if not self._has_mpv_fatal_error(cur_err):
                        marked_playing = True
                        self._ui_call(lambda s=playing_status: self.status.config(text=s))

            if self._closing:
                _terminate_proc(proc)
                return ("stopped", 0, "")

            if exited_rc is not None:
                if reader_t is not None:
                    reader_t.join(timeout=0.5)
                with err_lock:
                    err_txt = "\n".join(err_lines)
                if exited_rc != 0 or self._has_mpv_fatal_error(err_txt):
                    return ("failed", exited_rc, err_txt)
                return ("stopped", 0, err_txt)

            if not marked_playing and not self._closing:
                self._ui_call(lambda s=playing_status: self.status.config(text=s))

            try:
                final_rc = proc.wait()
            except Exception:
                final_rc = 0

            if reader_t is not None:
                reader_t.join(timeout=0.5)

            with err_lock:
                err_txt = "\n".join(err_lines)

            elapsed = time.monotonic() - t_start
            if (final_rc and final_rc != 0) or self._has_mpv_fatal_error(err_txt):
                # If mpv failed early (e.g. slow-network 403 / stream open error), allow automatic fallback
                if elapsed < 15.0:
                    return ("failed", final_rc, err_txt)
                return ("error", final_rc, err_txt)

            return ("played", 0, err_txt)
        finally:
            if self._closing:
                _terminate_proc(proc)
            try:
                if proc.stdout and not proc.stdout.closed:
                    proc.stdout.close()
            except Exception:
                pass
            if reader_t is not None:
                reader_t.join(timeout=0.5)
            _unregister_proc(proc)

    def _run_mpv_piped_fallback(self, ytdlp, deno, ffmpeg, url, muxed_fmt, title, mpv_env, playing_status):
        """Tier-3 fallback: streams media directly via `yt-dlp -o - | mpv --ytdl=no -`.

        Works identically to downloads even when mpv's internal FFmpeg/TLS stack rejects remote URLs.
        """
        ytdlp_env = _clean_system_env((deno, ytdlp, ffmpeg), for_tool=ytdlp)
        ff_args = ["--ffmpeg-location", os.path.dirname(os.path.abspath(ffmpeg))] if ffmpeg else []
        deno_args = _ytdlp_deno_args(ytdlp, deno)
        ytdlp_cmd = [
            ytdlp,
            "--no-playlist",
            "--no-colors",
            "--no-warnings",
            "--quiet",
            *ff_args,
            *deno_args,
            "-f", muxed_fmt,
            "-o", "-",
            "--",
            url,
        ]
        mpv_cmd = [
            self.mpv,
            "--ytdl=no",
            "--msg-level=all=error",
            "--force-window=immediate",
            "--vid=auto",
            "--aid=auto",
            "--cache=yes",
        ]
        clean_title = (title or "").replace("\r", " ").replace("\n", " ").strip()
        if clean_title:
            mpv_cmd.append(f"--force-media-title={clean_title}")
        mpv_cmd.extend(["--sub-auto=fuzzy", "--slang=el,en", "--", "-"])

        yt_err_lines = deque(maxlen=40)
        yt_err_lock = threading.Lock()
        yt_proc = None
        yt_err_t = None

        def _drain_yt_err(pipe):
            try:
                for raw in iter(pipe.readline, b""):
                    line = _strip_ansi(raw.decode("utf-8", errors="replace")).strip()
                    if line:
                        with yt_err_lock:
                            yt_err_lines.append(line)
            except Exception:
                pass
            finally:
                try:
                    pipe.close()
                except Exception:
                    pass

        with _YtdlpUse():
            if self._closing:
                return ("stopped", 0, "")
            yt_proc = subprocess.Popen(
                ytdlp_cmd,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=ytdlp_env,
                **_subprocess_kwargs(new_group=True),
            )
            _register_proc(yt_proc)
            if yt_proc.stderr is not None:
                yt_err_t = threading.Thread(target=_drain_yt_err, args=(yt_proc.stderr,), daemon=True)
                yt_err_t.start()

            mpv_proc = None
            mpv_reader = None
            mpv_err_lines = deque(maxlen=60)
            mpv_err_lock = threading.Lock()
            try:
                # Pass yt-dlp stdout directly to mpv stdin, then close parent's handle so mpv close stops yt-dlp
                popen_kw = _subprocess_kwargs(new_group=not IS_WINDOWS)
                mpv_proc = subprocess.Popen(
                    mpv_cmd,
                    stdin=yt_proc.stdout,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    env=mpv_env,
                    **popen_kw,
                )
                _register_proc(mpv_proc)
                try:
                    yt_proc.stdout.close()
                except Exception:
                    pass

                def _drain_mpv(pipe):
                    try:
                        for raw in iter(pipe.readline, b""):
                            line = _strip_ansi(raw.decode("utf-8", errors="replace")).strip()
                            if line:
                                with mpv_err_lock:
                                    mpv_err_lines.append(line)
                    except Exception:
                        pass
                    finally:
                        try:
                            pipe.close()
                        except Exception:
                            pass

                if mpv_proc.stdout is not None:
                    mpv_reader = threading.Thread(target=_drain_mpv, args=(mpv_proc.stdout,), daemon=True)
                    mpv_reader.start()

                exited_rc = None
                marked_playing = False
                for step in range(40):
                    if self._closing:
                        break
                    time.sleep(0.2)
                    rc = mpv_proc.poll()
                    if rc is not None:
                        exited_rc = rc
                        break
                    if step == 14 and not marked_playing:
                        with mpv_err_lock:
                            cur_err = "\n".join(mpv_err_lines)
                        if not self._has_mpv_fatal_error(cur_err):
                            marked_playing = True
                            self._ui_call(lambda s=playing_status: self.status.config(text=s))

                if self._closing:
                    return ("stopped", 0, "")

                if exited_rc is None:
                    if not marked_playing and not self._closing:
                        self._ui_call(lambda s=playing_status: self.status.config(text=s))
                    try:
                        final_rc = mpv_proc.wait()
                    except Exception:
                        final_rc = 0
                else:
                    final_rc = exited_rc

                if mpv_reader is not None:
                    mpv_reader.join(timeout=0.5)
            finally:
                try:
                    if yt_proc.stdout and not yt_proc.stdout.closed:
                        yt_proc.stdout.close()
                except Exception:
                    pass
                _terminate_proc(yt_proc)
                _unregister_proc(yt_proc)
                if mpv_proc is not None:
                    _terminate_proc(mpv_proc)
                    try:
                        if mpv_proc.stdout and not mpv_proc.stdout.closed:
                            mpv_proc.stdout.close()
                    except Exception:
                        pass
                    _unregister_proc(mpv_proc)
                if mpv_reader is not None:
                    mpv_reader.join(timeout=0.5)
                if yt_err_t is not None:
                    yt_err_t.join(timeout=0.5)

        with mpv_err_lock:
            mpv_txt = "\n".join(mpv_err_lines)
        with yt_err_lock:
            yt_txt = "\n".join(yt_err_lines)
        combined = "\n".join(p for p in (yt_txt, mpv_txt) if p)

        if (final_rc and final_rc != 0) or self._has_mpv_fatal_error(mpv_txt):
            return ("failed", final_rc, combined)
        return ("played" if marked_playing else "stopped", 0, combined)

    def _play_thread(self, url, quality, ytdlp, play_seq=None):
        try:
            def _is_stale():
                return play_seq is not None and play_seq != getattr(self, "_play_seq", play_seq)

            def _clear_play_status(expected, outcome):
                if _is_stale() or self._closing:
                    return
                def _apply():
                    if _is_stale() or self._closing:
                        return
                    with self._dl_lock:
                        has_active_dl = any(not e.get("cancelled") for e in self._active_downloads.values())
                    cur = getattr(self.status, "_text", "")
                    if outcome == "played":
                        if cur == expected:
                            self.status.config(text="■ stopped")
                    elif not has_active_dl and cur.startswith(("⏳ loading", "⏳ retrying", "⏳ streaming", "▶ playing")):
                        self.status.config(text="■ stopped")
                self._ui_call(_apply)

            qlabel = f"{quality}p" if quality is not None else "best"
            self._ui_call(lambda: self.status.config(text=f"⏳ loading ({qlabel})…"))

            _wait_if_ytdlp_updating()
            if self._closing or _is_stale():
                return

            primary_fmt, muxed_fmt = self._build_play_format_selectors(quality)

            ffmpeg = find_ffmpeg()
            deno = ensure_deno(
                status_cb=lambda m: self._ui_call(lambda msg=m: self.status.config(text=msg)),
                is_cancelled=lambda: self._closing or _is_stale(),
            )
            if deno and _verify_deno_status(deno) == "invalid":
                deno = None
            if self._closing or _is_stale():
                return
            _wait_if_ytdlp_updating()
            if self._closing or _is_stale():
                return
            self._ui_call(lambda: self.status.config(text=f"⏳ loading ({qlabel})…"))

            # Clean environment for mpv across Windows, Linux (Native/AppImage/Flatpak) & macOS
            mpv_env = _clean_system_env((deno, ytdlp, ffmpeg, self.mpv), for_tool=self.mpv)
            mpv_env.pop("PYTHONHOME", None)
            mpv_env.pop("PYTHONPATH", None)

            playing_status = f"▶ playing ({qlabel})"
            last_err = ""
            resolved_title = ""

            # ── Tier 1: Direct stream resolution via yt-dlp + Deno → mpv (--ytdl=no) ──
            stream_info, resolve_err = self._resolve_play_streams(
                ytdlp, deno, ffmpeg, url, primary_fmt, max_height=quality
            )
            if self._closing or _is_stale():
                return

            if stream_info:
                resolved_title = stream_info.get("title") or ""
                cmd1 = self._build_mpv_direct_cmd(stream_info)
                outcome, rc, err_txt = self._run_mpv_instance(cmd1, mpv_env, playing_status)
                if outcome in ("played", "stopped") or self._closing:
                    _clear_play_status(playing_status, outcome)
                    return
                if outcome == "error":
                    _LOG.error("mpv playback error (rc=%s) for %s:\n%s", rc, url, err_txt)
                    err_line = last_error_line(err_txt) if err_txt.strip() else f"mpv exited (code {rc})"
                    self._ui_call(lambda m=err_line: self.status.config(text=f"✗ mpv: {m[:55]}"))
                    return
                _LOG.warning("Tier-1 direct playback failed (rc=%s) for %s; trying fallback:\n%s", rc, url, err_txt)
                last_err = err_txt or f"mpv exited (code {rc})"
            else:
                _LOG.warning("Tier-1 stream resolve failed for %s: %s", url, resolve_err)
                last_err = resolve_err

            if self._closing or _is_stale():
                return

            # ── Tier 2: Single muxed progressive/HLS stream fallback → mpv (--ytdl=no) ──
            need_tier2 = (not stream_info) or stream_info.get("is_dual", False)
            if need_tier2:
                self._ui_call(lambda: self.status.config(text=f"⏳ retrying stream ({qlabel})…"))
                mux_info, mux_err = self._resolve_play_streams(
                    ytdlp, deno, ffmpeg, url, muxed_fmt, max_height=quality
                )
                if self._closing or _is_stale():
                    return
                if mux_info:
                    if not resolved_title:
                        resolved_title = mux_info.get("title") or ""
                    if stream_info and stream_info.get("is_dual") and mux_info.get("is_dual"):
                        _LOG.warning("Tier-2 returned dual stream for %s; skipping to pipe fallback to keep audio", url)
                        outcome, rc, err_txt = ("failed", 0, "no single muxed stream available")
                    else:
                        cmd2 = self._build_mpv_direct_cmd(mux_info)
                        outcome, rc, err_txt = self._run_mpv_instance(cmd2, mpv_env, playing_status)
                        if outcome in ("played", "stopped") or self._closing:
                            _clear_play_status(playing_status, outcome)
                            return
                    if outcome == "error":
                        _LOG.error("mpv Tier-2 error (rc=%s) for %s:\n%s", rc, url, err_txt)
                        err_line = last_error_line(err_txt) if err_txt.strip() else f"mpv exited (code {rc})"
                        self._ui_call(lambda m=err_line: self.status.config(text=f"✗ mpv: {m[:55]}"))
                        return
                    _LOG.warning("Tier-2 muxed playback failed (rc=%s) for %s; trying pipe fallback:\n%s", rc, url, err_txt)
                    last_err = err_txt or last_err
                elif mux_err:
                    _LOG.warning("Tier-2 muxed resolve failed for %s: %s", url, mux_err)
                    last_err = mux_err or last_err

            if self._closing or _is_stale():
                return

            # ── Tier 3: Direct yt-dlp pipe-to-mpv fallback (`yt-dlp -o - | mpv -`) ──
            self._ui_call(lambda: self.status.config(text=f"⏳ streaming via yt-dlp ({qlabel})…"))
            outcome, rc, err_txt = self._run_mpv_piped_fallback(
                ytdlp, deno, ffmpeg, url, muxed_fmt, resolved_title, mpv_env, playing_status
            )
            if outcome in ("played", "stopped") or self._closing:
                _clear_play_status(playing_status, outcome)
                return

            final_err_blob = err_txt.strip() or last_err.strip()
            _LOG.error("All playback tiers failed (rc=%s) for %s:\n%s", rc, url, final_err_blob)
            err_line = last_error_line(final_err_blob) if final_err_blob else f"mpv exited (code {rc})"
            self._ui_call(lambda m=err_line: self.status.config(text=f"✗ mpv: {m[:55]}"))

        except Exception as e:
            _LOG.exception("Playback error for %s", url)
            msg = _strip_ansi(str(e))
            self._ui_call(lambda: self.status.config(text=f"✗ {msg[:60]}"))


# Direct module-level exports for pure playback helpers (ideal for unit tests & external reuse)
build_play_format_selectors = PlaybackMixin._build_play_format_selectors
is_direct_playable_fmt = PlaybackMixin._is_direct_playable_fmt
extract_stream_info_from_json = PlaybackMixin._extract_stream_info_from_json
has_mpv_fatal_error = PlaybackMixin._has_mpv_fatal_error


# ══════════════════════════════════════════════════════════════════════════════
# Media Download & Subtitle Muxing Pipeline & DownloadMixin
# ══════════════════════════════════════════════════════════════════════════════

def extract_printed_path(text: str) -> str | None:
    """Finds the last existing file path printed by yt-dlp."""
    for line in reversed((text or "").splitlines()):
        candidate = _strip_ansi(line).strip()
        if candidate and os.path.isfile(candidate):
            return candidate
    return None


def read_path_file(path_file: str) -> str | None:
    """Reads the final downloaded filepath written via yt-dlp --print-to-file."""
    encodings = ["utf-8"]
    pref = locale.getpreferredencoding(False)
    if pref and pref.lower() != "utf-8":
        encodings.append(pref)
    for enc in encodings:
        try:
            with open(path_file, "r", encoding=enc, errors="strict") as f:
                content = f.read()
            for line in reversed(content.splitlines()):
                cand = line.strip()
                if cand and os.path.isfile(cand):
                    return cand
        except Exception:
            continue
    return None


def parse_progress_line(line: str, label: str) -> str | None:
    """Parses a `JKTPROG|pct|speed|eta` line into a formatted status string, or None."""
    if not line.startswith("JKTPROG|"):
        return None
    parts = line.split("|")
    pct = parts[1].strip() if len(parts) > 1 else ""
    spd = parts[2].strip() if len(parts) > 2 else ""
    eta = parts[3].strip() if len(parts) > 3 else ""
    if not pct or pct.upper() == "NA":
        return None
    extra = []
    if spd and spd.upper() not in ("NA", "UNKNOWN", "N/A"):
        extra.append(spd)
    if eta and eta.upper() not in ("NA", "UNKNOWN", "N/A"):
        extra.append(f"ETA {eta}")
    meta = f" ({' · '.join(extra)})" if extra else ""
    return f"⬇ {label} {pct}{meta}"


def choose_subtitle_mux_params(video_path: str) -> tuple[str, str, list[str]]:
    """Selects container extension, subtitle codec, and extra FFmpeg flags for stream-copy muxing.

    MP4/M4V/MOV containers use `mov_text` + `+faststart`; WebM/MKV (VP9/AV1/Opus) fall back to `.mkv` + `srt`.
    """
    _, orig_ext = os.path.splitext(video_path)
    orig_ext_low = orig_ext.lower()
    if orig_ext_low in (".mp4", ".m4v", ".mov"):
        return orig_ext_low, "mov_text", ["-movflags", "+faststart"]
    return ".mkv", "srt", []


def select_best_source_subtitle_lang(info: dict) -> tuple[str | None, bool]:
    """Selects the single best source subtitle key from yt-dlp JSON info: (lang_key, is_auto)."""
    if not isinstance(info, dict):
        return (None, False)
    manual_keys = [
        k for k in (info.get("subtitles") or {}).keys()
        if k and k.lower() != "live_chat"
    ]
    if manual_keys:
        manual_keys.sort(key=lambda k: (0 if "-orig" in k.lower() else 1, len(k), k))
        return (manual_keys[0], False)
    auto_keys = [
        k for k in (info.get("automatic_captions") or {}).keys()
        if k and k.lower() != "live_chat"
    ]
    if auto_keys:
        orig_keys = [k for k in auto_keys if "-orig" in k.lower()]
        chosen = sorted(orig_keys or auto_keys, key=lambda k: (len(k), k))[0]
        return (chosen, True)
    return (None, False)


def _fetch_subtitles(
    ytdlp: str,
    url: str,
    priority_str: str,
    auto_only: bool,
    out_dir: str,
    exact_lang: str,
    ff_args: list[str],
    deno_args: list[str],
    ytdlp_env: dict[str, str],
    is_cancelled: Callable[[], bool],
    proc_hook: Callable,
) -> list[str]:
    """Downloads subtitle files in `out_dir` and returns them sorted deterministically."""
    if is_cancelled():
        return []
    os.makedirs(out_dir, exist_ok=True)
    sub_flag = (
        ["--write-auto-subs", "--no-write-subs"]
        if auto_only
        else ["--write-subs", "--no-write-auto-subs"]
    )
    sub_cmd = [
        ytdlp,
        "--no-playlist",
        "--no-colors",
        *ff_args,
        *deno_args,
        *sub_flag,
        "--sub-langs", priority_str,
        "--convert-subs", "srt",
        "--skip-download",
        "--no-abort-on-error",
        "-P", out_dir,
        "-o", "sub",
        "--",
        url,
    ]
    try:
        with _YtdlpUse():
            _run_capture(sub_cmd, timeout=45, env=ytdlp_env, proc_hook=proc_hook)
    except subprocess.TimeoutExpired:
        _LOG.warning("Subtitle fetch timed out (%s)", priority_str)
        return []

    found_files: list[str] = []
    for fname in os.listdir(out_dir):
        if not fname.lower().endswith((".srt", ".vtt", ".ass")):
            continue
        fp = os.path.join(out_dir, fname)
        try:
            if os.path.getsize(fp) <= 0:
                continue
        except OSError:
            continue
        if fname.lower().endswith(".srt") and not _parse_and_clean_srt(fp):
            continue
        found_files.append(fp)

    def _sort_key(fp: str):
        bn = os.path.basename(fp).lower()
        ext_rank = 0 if bn.endswith(".srt") else 1
        exact_rank = 0 if (exact_lang and f".{exact_lang}." in bn) else 1
        orig_rank = 0 if "-orig." in bn else 1
        return (ext_rank, exact_rank, orig_rank, len(bn), bn)

    found_files.sort(key=_sort_key)
    return found_files


def _probe_single_source_lang(
    ytdlp: str,
    url: str,
    deno_args: list[str],
    ytdlp_env: dict[str, str],
    is_cancelled: Callable[[], bool],
    proc_hook: Callable,
) -> tuple[str | None, bool]:
    """Detects a single available source subtitle language without bulk-downloading 150 languages."""
    if is_cancelled():
        return (None, False)
    probe_cmd = [
        ytdlp, "--no-playlist", "--no-colors",
        *deno_args,
        "--dump-single-json", "--skip-download", "--no-warnings",
        "--", url,
    ]
    try:
        with _YtdlpUse():
            pr = _run_capture(probe_cmd, timeout=25, env=ytdlp_env, proc_hook=proc_hook)
    except subprocess.TimeoutExpired:
        _LOG.warning("Subtitle language probe timed out for %s", url)
        return (None, False)
    if pr.returncode != 0 or not pr.stdout.strip():
        return (None, False)
    try:
        info = json.loads(pr.stdout)
    except Exception:
        return (None, False)
    return select_best_source_subtitle_lang(info)


def _ensure_srt_file(
    ffmpeg: str,
    sub_path: str,
    work_dir: str,
    ffmpeg_env: dict[str, str],
    proc_hook: Callable,
) -> str:
    """Converts non-SRT subtitle formats (VTT/ASS) into SRT via FFmpeg when needed."""
    if sub_path.lower().endswith(".srt"):
        return sub_path
    conv_srt = os.path.join(work_dir, "src_converted.srt")
    try:
        cr = _run_capture(
            [ffmpeg, "-y", "-i", sub_path, conv_srt],
            timeout=30,
            env=ffmpeg_env,
            proc_hook=proc_hook,
        )
    except subprocess.TimeoutExpired:
        _LOG.warning("Subtitle conversion timed out (%s)", sub_path)
        return sub_path
    if cr.returncode == 0 and os.path.isfile(conv_srt) and _parse_and_clean_srt(conv_srt):
        return conv_srt
    return sub_path


def _mux_subtitles_into_video(
    ffmpeg: str,
    video_path: str,
    sub_file: str,
    lang_code: str,
    dl_id: int,
    ffmpeg_env: dict[str, str],
    is_cancelled: Callable[[], bool],
    proc_hook: Callable,
) -> tuple[bool, str | None]:
    """Stream-copies video/audio and embeds `sub_file` as default subtitle track."""
    base_no_ext, _ = os.path.splitext(video_path)
    iso_lang = _SUB_ISO639_2.get(lang_code, lang_code[:3])
    out_ext, sub_codec, extra_ff = choose_subtitle_mux_params(video_path)

    out_path = f"{base_no_ext}_subbed_{dl_id}{out_ext}"
    _register_temp(out_path)
    try:
        ff_cmd = [
            ffmpeg, "-y",
            "-i", video_path,
            "-i", sub_file,
            "-map", "0:v:0",
            "-map", "0:a?",
            "-map", "1:0",
            "-c", "copy",
            "-c:s", sub_codec,
            "-disposition:s:0", "default",
            "-metadata:s:s:0", f"language={iso_lang}",
            *extra_ff,
            out_path,
        ]
        try:
            r = _run_capture(ff_cmd, timeout=600, env=ffmpeg_env, proc_hook=proc_hook)
        except subprocess.TimeoutExpired:
            _LOG.warning("FFmpeg subtitle mux timeout for %s", video_path)
            return (False, "mux_timeout")
        if is_cancelled():
            return (False, None)
        if r.returncode == 0 and os.path.exists(out_path):
            final_target = f"{base_no_ext}{out_ext}"
            if final_target != video_path and os.path.exists(final_target):
                idx_dup = 1
                while os.path.exists(f"{base_no_ext} ({idx_dup}){out_ext}"):
                    idx_dup += 1
                final_target = f"{base_no_ext} ({idx_dup}){out_ext}"
            _safe_replace(out_path, final_target)
            if final_target != video_path and os.path.exists(video_path):
                try:
                    os.remove(video_path)
                except OSError:
                    pass
            return (True, None)
        _LOG.warning("FFmpeg subtitle mux failed (rc=%s): %s", r.returncode, (r.stderr or "")[-240:])
        return (False, "mux_error")
    finally:
        _unregister_temp(out_path)
        if os.path.exists(out_path):
            try:
                os.remove(out_path)
            except OSError:
                pass


def embed_subtitles_for_download(
    *,
    dl_id: int,
    ytdlp: str,
    ffmpeg: str | None,
    url: str,
    video_path: str,
    lang_code: str,
    lang_priority: str,
    ff_args: list[str],
    deno_args: list[str],
    ytdlp_env: dict[str, str],
    ffmpeg_env: dict[str, str],
    is_cancelled: Callable[[], bool],
    proc_hook: Callable,
    status_cb: Callable[[str], None],
) -> tuple[str | None, str | None]:
    """Resolves (native or translated) subtitles and muxes them into `video_path`.

    Returns `(mode, error_code)` where `mode` is `"native"`, `"translated"`, or `None`.
    """
    if not ffmpeg or is_cancelled():
        return (None, None)

    tmp_dir = tempfile.mkdtemp(prefix="jkt_sub_")
    _register_temp(tmp_dir)
    try:
        # 1. Manual subtitles, then 2. Auto-captions in requested language
        subs = _fetch_subtitles(
            ytdlp, url, lang_priority, False, tmp_dir, lang_code,
            ff_args, deno_args, ytdlp_env, is_cancelled, proc_hook,
        )
        if not subs and not is_cancelled():
            subs = _fetch_subtitles(
                ytdlp, url, lang_priority, True, tmp_dir, lang_code,
                ff_args, deno_args, ytdlp_env, is_cancelled, proc_hook,
            )

        sub_file = subs[0] if subs else None
        sub_mode = "native" if sub_file else None
        if sub_file and not sub_file.lower().endswith(".srt"):
            sub_file = _ensure_srt_file(ffmpeg, sub_file, tmp_dir, ffmpeg_env, proc_hook)
        if sub_file and sub_file.lower().endswith(".srt"):
            cleaned_native = os.path.join(tmp_dir, f"sub.{lang_code}.clean.srt")
            if _write_clean_srt(sub_file, cleaned_native):
                sub_file = cleaned_native

        # 3. Translation fallback: prefer EN<->EL, otherwise probe 1 targeted original language
        target_label = "Greek" if lang_code == "el" else "English"
        fb_candidates = (
            [("en", "en,en-orig,en.*"), ("auto", ".*-orig")]
            if lang_code == "el"
            else [("el", "el,el-orig,el.*"), ("auto", ".*-orig")]
        )
        for fb_lang, fb_priority in fb_candidates:
            if sub_file or is_cancelled():
                break
            src_dir = os.path.join(tmp_dir, f"src_{fb_lang}")
            if fb_lang == "auto":
                probed_key, probed_is_auto = _probe_single_source_lang(
                    ytdlp, url, deno_args, ytdlp_env, is_cancelled, proc_hook,
                )
                if probed_key:
                    fb_subs = _fetch_subtitles(
                        ytdlp, url, probed_key, probed_is_auto, src_dir, probed_key,
                        ff_args, deno_args, ytdlp_env, is_cancelled, proc_hook,
                    )
                else:
                    fb_subs = _fetch_subtitles(
                        ytdlp, url, ".*-orig", True, src_dir, "",
                        ff_args, deno_args, ytdlp_env, is_cancelled, proc_hook,
                    )
            else:
                fb_subs = _fetch_subtitles(
                    ytdlp, url, fb_priority, False, src_dir, fb_lang,
                    ff_args, deno_args, ytdlp_env, is_cancelled, proc_hook,
                )
                if not fb_subs and not is_cancelled():
                    fb_subs = _fetch_subtitles(
                        ytdlp, url, fb_priority, True, src_dir, fb_lang,
                        ff_args, deno_args, ytdlp_env, is_cancelled, proc_hook,
                    )
            if not fb_subs or is_cancelled():
                continue

            src_sub = _ensure_srt_file(ffmpeg, fb_subs[0], src_dir, ffmpeg_env, proc_hook)
            if src_sub.lower().endswith(".srt") and not is_cancelled():
                dir_tag = f"{'AUTO' if fb_lang == 'auto' else fb_lang.upper()}→{lang_code.upper()}"
                status_cb(f"🌐 Translating subtitles to {target_label}…")
                dst_srt = os.path.join(tmp_dir, f"sub.{lang_code}.translated.srt")
                ok = _translate_srt_file(
                    src_sub,
                    dst_srt,
                    target_lang=lang_code,
                    src_lang=fb_lang,
                    is_cancelled=is_cancelled,
                    on_progress=lambda pct, dt=dir_tag: status_cb(f"🌐 Translating {dt} ({pct}%)…"),
                )
                if ok:
                    sub_file = dst_srt
                    sub_mode = "translated"
                else:
                    break

        if not sub_file or is_cancelled():
            return (None, None)

        mux_ok, mux_err = _mux_subtitles_into_video(
            ffmpeg, video_path, sub_file, lang_code, dl_id, ffmpeg_env, is_cancelled, proc_hook,
        )
        return (sub_mode, None) if mux_ok else (None, mux_err)
    except Exception as exc:
        _LOG.exception("Subtitle embedding exception: %s", exc)
        return (None, "mux_error")
    finally:
        _unregister_temp(tmp_dir)
        shutil.rmtree(tmp_dir, ignore_errors=True)


class DownloadMixin:
    """Mixin providing cancellable MP3/MP4 download execution with live progress & subtitle embedding."""

    _extract_printed_path = staticmethod(extract_printed_path)
    _read_path_file = staticmethod(read_path_file)

    def _run_ytdlp_with_progress(self, dl_id, cmd, env, label):
        """Runs yt-dlp with live progress parsing (%, speed, ETA) & cancellation support."""
        proc = subprocess.Popen(
            cmd,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
            env=env,
            **_subprocess_kwargs(new_group=True),
        )
        _register_proc(proc)
        self._set_dl_proc(dl_id, proc)

        collected_lines = []
        last_ui_ts = 0.0

        try:
            if proc.stdout:
                for raw_line in proc.stdout:
                    if self._closing or self._is_dl_cancelled(dl_id):
                        _terminate_proc(proc)
                        break

                    line = _strip_ansi(raw_line).strip()
                    if not line:
                        continue

                    if line.startswith("JKTPROG|"):
                        now = time.monotonic()
                        if now - last_ui_ts >= 0.16:
                            last_ui_ts = now
                            status_msg = parse_progress_line(line, label)
                            if status_msg:
                                self._update_dl_status(dl_id, status_msg, respect_notice=True)
                        continue

                    if "[Merger]" in line or "[ExtractAudio]" in line:
                        self._update_dl_status(
                            dl_id, f"⚙ {label}: processing with FFmpeg…", respect_notice=True
                        )

                    collected_lines.append(line)

            try:
                proc.wait(timeout=5 if (self._closing or self._is_dl_cancelled(dl_id)) else None)
            except subprocess.TimeoutExpired:
                _terminate_proc(proc)
                try:
                    proc.wait(timeout=2)
                except Exception:
                    pass
            return proc.returncode, "\n".join(collected_lines)
        finally:
            try:
                if proc.stdout:
                    proc.stdout.close()
            except Exception:
                pass
            self._set_dl_proc(dl_id, None)
            _unregister_proc(proc)

    def _download_thread(self, dl_id, ytdlp, ffmpeg, url, title, dl_dir, fmt, quality=None, subtitle=None):
        path_file = None
        stage_dir = None
        outcome = None  # (full_text, brief_text, folder_or_none)
        try:
            is_cancelled = lambda: self._is_dl_cancelled(dl_id) or self._closing
            deno = ensure_deno(
                status_cb=lambda m: self._ui_call(lambda msg=m: self._update_dl_status(dl_id, msg)),
                is_cancelled=is_cancelled,
            )
            if is_cancelled():
                return

            ytdlp_env = _clean_system_env((ytdlp, ffmpeg, deno), for_tool=ytdlp)
            ffmpeg_env = _clean_system_env((ytdlp, ffmpeg), for_tool=ffmpeg) if ffmpeg else ytdlp_env
            ff_args = ["--ffmpeg-location", os.path.dirname(os.path.abspath(ffmpeg))] if ffmpeg else []
            deno_args = _ytdlp_deno_args(ytdlp, deno)

            fd, path_file = tempfile.mkstemp(prefix="jkt_dlpath_", suffix=".txt")
            os.close(fd)
            _register_temp(path_file)

            try:
                stage_dir = tempfile.mkdtemp(prefix=".jkt_stage_", dir=dl_dir)
            except Exception:
                stage_dir = tempfile.mkdtemp(prefix="jkt_stage_")
            _register_temp(stage_dir)

            if quality:
                q_suffix = f" [{quality}{'p' if fmt == 'mp4' else 'kbps'}]"
                out_tpl = f"%(title).88B [%(id)s]{q_suffix}.%(ext)s"
            else:
                out_tpl = "%(title).100B [%(id)s].%(ext)s"

            common_args = [
                ytdlp,
                "--no-playlist",
                "--no-colors",
                "--windows-filenames",
                "--force-overwrites",
                "--newline",
                "--progress",
                "--progress-template",
                "download:JKTPROG|%(progress._percent_str)s|%(progress._speed_str)s|%(progress._eta_str)s",
                "--no-simulate",
                "--print-to-file", "after_move:%(filepath)s", path_file,
                "--print", "after_move:filepath",
                "-P", f"home:{dl_dir}",
                "-P", f"temp:{stage_dir}",
                *ff_args,
                *deno_args,
            ]

            if fmt == "mp3":
                audio_quality = f"{quality}K" if quality else "0"
                qlabel = f"MP3 {quality}kbps" if quality else "MP3"
                cmd = [
                    *common_args,
                    "-f", "bestaudio/best",
                    "--extract-audio",
                    "--audio-format", "mp3",
                    "--audio-quality", audio_quality,
                    "-o", out_tpl,
                    "--",
                    url,
                ]
                with _YtdlpUse():
                    rc, out_log = self._run_ytdlp_with_progress(dl_id, cmd, ytdlp_env, qlabel)

                if self._is_dl_cancelled(dl_id):
                    return

                saved_path = read_path_file(path_file) or extract_printed_path(out_log)
                if rc == 0 and saved_path:
                    outcome = (f"✓ Saved MP3 → {dl_dir}", f"✓ {qlabel} ready", dl_dir)
                else:
                    err = last_error_line(out_log)
                    outcome = (f"✗ {err[:58]}", f"✗ {qlabel}: {err[:34]}", None)
                return

            height = quality if quality else MAX_HEIGHT
            qlabel = f"MP4 {height}p" if quality else "MP4"
            if ffmpeg:
                fmt_selector = (
                    f"bestvideo[height<={height}][ext=mp4]+bestaudio[ext=m4a]/"
                    f"bestvideo[height<={height}]+bestaudio/"
                    f"best[height<={height}][ext=mp4]/"
                    f"best[height<={height}]"
                )
                merge_args = ["--merge-output-format", "mp4"]
            else:
                fmt_selector = f"best[height<={height}][ext=mp4]/best[height<={height}]"
                merge_args = []

            cmd = [
                *common_args,
                "-f", fmt_selector,
                *merge_args,
                "-o", out_tpl,
                "--",
                url,
            ]
            with _YtdlpUse():
                rc, out_log = self._run_ytdlp_with_progress(dl_id, cmd, ytdlp_env, qlabel)

            if self._is_dl_cancelled(dl_id):
                return

            video_path = read_path_file(path_file) or extract_printed_path(out_log)
            if rc != 0 or not video_path:
                err = last_error_line(out_log)
                outcome = (f"✗ {err[:58]}", f"✗ {qlabel}: {err[:34]}", None)
                return

            if subtitle and subtitle != "none":
                if not ffmpeg:
                    sub_note = "ffmpeg missing for subtitles"
                else:
                    self._update_dl_status(dl_id, "🔍 Finding subtitles…", respect_notice=True)
                    lang_map = {"el": "el,el-orig,el.*", "en": "en,en-orig,en.*"}
                    lang_str = lang_map.get(subtitle, subtitle)
                    sub_res, sub_err = embed_subtitles_for_download(
                        dl_id=dl_id,
                        ytdlp=ytdlp,
                        ffmpeg=ffmpeg,
                        url=url,
                        video_path=video_path,
                        lang_code=subtitle,
                        lang_priority=lang_str,
                        ff_args=ff_args,
                        deno_args=deno_args,
                        ytdlp_env=ytdlp_env,
                        ffmpeg_env=ffmpeg_env,
                        is_cancelled=is_cancelled,
                        proc_hook=lambda p: self._set_dl_proc(dl_id, p),
                        status_cb=lambda msg: self._update_dl_status(dl_id, msg, respect_notice=True),
                    )
                    if self._is_dl_cancelled(dl_id):
                        return
                    if sub_res == "translated":
                        sub_note = (
                            "with Greek subtitles (translated)"
                            if subtitle == "el"
                            else "with English subtitles (translated)"
                        )
                    elif sub_res == "native":
                        sub_note = "with Greek subtitles" if subtitle == "el" else "with English subtitles"
                    elif sub_err == "mux_timeout":
                        sub_note = "subtitle embed timeout"
                    elif sub_err == "mux_error":
                        sub_note = "subtitle embed error"
                    else:
                        sub_note = "Greek subtitles not found" if subtitle == "el" else "English subtitles not found"
            else:
                sub_note = "no subtitles"

            if not self._is_dl_cancelled(dl_id):
                outcome = (f"✓ Saved ({sub_note}) → {dl_dir}", f"✓ {qlabel} ready", dl_dir)

        except Exception as e:
            if not self._is_dl_cancelled(dl_id):
                _LOG.exception("Download error for %s", url)
                msg = _strip_ansi(str(e))
                outcome = (f"✗ {msg[:60]}", f"✗ Error: {msg[:38]}", None)
        finally:
            if path_file:
                _unregister_temp(path_file)
                if os.path.exists(path_file):
                    try:
                        os.remove(path_file)
                    except OSError:
                        pass
            if stage_dir:
                _unregister_temp(stage_dir)
                shutil.rmtree(stage_dir, ignore_errors=True)

            with self._dl_lock:
                entry = self._active_downloads.pop(dl_id, None)
                was_cancelled = bool(entry is None or entry.get("cancelled"))
                remaining = [e for e in self._active_downloads.values() if not e.get("cancelled")]
                rem_cnt = len(remaining)
                seq_after = None
                if not was_cancelled and outcome is not None:
                    self._dl_status_seq += 1
                    seq_after = self._dl_status_seq
                    self._dl_notice_until = (time.monotonic() + 2.2) if rem_cnt > 0 else 0.0

            self._ui_call(self._update_stop_btn_state)

            if not was_cancelled and outcome is not None:
                full_text, brief_text, done_folder = outcome
                if rem_cnt == 0:
                    self._ui_call(
                        lambda t=full_text, fl=done_folder: self.status.config(text=t, folder=fl)
                    )
                else:
                    rem_word = "1 active" if rem_cnt == 1 else f"{rem_cnt} active"
                    combined = f"{brief_text} · [{rem_word}]"
                    self._ui_call(
                        lambda t=combined, fl=done_folder, sq=seq_after: (
                            self.status.config(text=t, folder=fl),
                            self.after(2400, lambda s=sq: self._restore_active_dl_status(s)),
                        )
                    )


# ══════════════════════════════════════════════════════════════════════════════
# Main Application Window (App)
# ══════════════════════════════════════════════════════════════════════════════

class App(PlaybackMixin, DownloadMixin, tk.Tk):
    def __init__(self):
        if IS_WINDOWS:
            _enable_windows_dpi_awareness()
            try:
                import ctypes
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                    "JKT.FreePlayer"
                )
            except Exception:
                pass

        super().__init__(className="JKTFreePlayer")

        self.title(f"JKT FreePlayer v{__version__}")
        self.configure(bg=BG_APP)
        _apply_windows_dark_titlebar(self)

        try:
            _dpi = float(self.winfo_fpixels("1i"))
        except Exception:
            _dpi = 96.0
        self._ui_scale = max(1.0, min(2.0, _dpi / 96.0))

        self.ui_font        = _pick_ui_font(self)
        self.font_title     = tkfont.Font(family=self.ui_font, size=9, weight="bold")
        self.font_channel   = tkfont.Font(family=self.ui_font, size=8)
        self.font_channel_u = tkfont.Font(family=self.ui_font, size=8, underline=True)
        self.font_dur       = tkfont.Font(family=self.ui_font, size=8, weight="bold")
        self.font_card_btn  = tkfont.Font(family=self.ui_font, size=8, weight="bold")
        self.font_card_link = tkfont.Font(family=self.ui_font, size=9)
        self.renderer       = GlassRenderer(cache_limit=500)

        self._dynamic_thumbs    = False
        self._columns           = COLUMNS
        self._results           = RESULTS
        self._play_quality      = None
        self._last_ytdlp_update = 0
        self._last_deno_update  = 0
        self._download_dir      = self._default_download_dir()
        self._default_subtitle  = "none"
        self._win_w             = None
        self._win_h             = None
        self._win_maximized     = False
        self._load_prefs()

        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        min_w = min(sw - 40, self._px(920))
        min_h = min(sh - 60, self._px(500))
        def_w = min(sw - 40, max(self._px(1020), self._columns * 252 + 34))
        def_h = min(int(sh * 0.80), self._px(840))
        WIN_W = max(min_w, min(sw - 40, self._win_w or def_w))
        WIN_H = max(min_h, min(sh - 60, self._win_h or def_h))
        x = max(0, (sw - WIN_W) // 2)
        y = max(0, (sh - WIN_H) // 2)
        self.geometry(f"{WIN_W}x{WIN_H}+{x}+{y}")
        self.minsize(min_w, min_h)
        self.resizable(True, True)

        self._videos               = []
        self._last_tw              = 0
        self._last_cols            = self._columns
        self._resize_after_id      = None
        self._closing              = False
        self._exit_on_close        = False
        self._req_id               = 0
        self._render_gen           = 0
        self._play_seq             = 0
        self._active_popup         = None
        self._active_hover_tooltip = None
        self._last_click_serial    = None
        self._wheel_accum          = 0.0
        self._wheel_last_ts        = 0.0
        self._search_proc          = None
        self._search_proc_lock     = threading.Lock()

        self._thumb_pool       = ThreadPoolExecutor(max_workers=8)
        self._http_local       = threading.local()
        self._http_sessions    = []
        self._http_lock        = threading.Lock()
        self._thumb_cache      = OrderedDict()
        self._thumb_cache_lock = threading.Lock()

        self._dl_lock              = threading.Lock()
        self._dl_seq               = 0
        self._active_downloads     = {}
        self._dl_status_seq        = 0
        self._dl_notice_until      = 0.0
        self._dl_focus_id          = None
        self._dl_focus_until       = 0.0
        self._sig_closed           = False

        self.query           = tk.StringVar()
        self.history         = []
        self.forward_history = []
        self._current_page   = None
        self._icon_ref       = None
        self._topbar_icon    = None
        self._about_win      = None
        self._donate_win     = None

        self._load_icon()
        self._setup_ui()
        self._show_welcome()

        self.bind_all("<Button-1>", self._on_global_click, add="+")
        self.bind_all("<KeyPress>", self._on_global_keypress, add="+")
        self.bind_all("<Alt-Left>",  lambda e: self._go_back() if self._event_in_main(e) else None)
        self.bind_all("<Alt-Right>", lambda e: self._go_forward() if self._event_in_main(e) else None)
        self.bind_all("<Escape>",    lambda e: self._close_active_popup() if self._event_in_main(e) else None)
        self.bind("<FocusOut>",      self._on_app_focus_out, add="+")
        self.bind("<Unmap>",         self._on_app_unmap, add="+")

        self.protocol("WM_DELETE_WINDOW", self._on_close)
        if self._win_maximized:
            self.after_idle(self._apply_maximized_state)

        self.mpv = find_mpv()
        if not self.mpv:
            self.after(500, self._warn_mpv)

        self.after(1200, self._check_deno_install)
        self.after(2000, self._check_ytdlp_update)
        self.after(3200, self._check_deno_update)

    def _px(self, value):
        """Scales UI dimensions in pixels based on the actual display DPI."""
        return int(round(value * self._ui_scale))

    @staticmethod
    def _default_download_dir():
        return os.path.join(os.path.expanduser("~"), "Downloads", "JKTFreePlayer")

    def _get_http_session(self):
        """Returns a thread-local requests.Session (100% thread-safe inside ThreadPoolExecutor)."""
        sess = getattr(self._http_local, "session", None)
        if sess is None:
            sess = requests.Session()
            sess.headers.update({"User-Agent": f"JKTFreePlayer/{__version__}"})
            self._http_local.session = sess
            with self._http_lock:
                self._http_sessions.append(sess)
        return sess

    def _close_http_sessions(self):
        with self._http_lock:
            sessions = list(self._http_sessions)
            self._http_sessions.clear()
        for s in sessions:
            try:
                s.close()
            except Exception:
                pass

    def _focus_search(self, _e=None):
        self._search_bar.entry.focus_set()
        self._search_bar.entry.select_range(0, "end")

    def _event_in_main(self, event):
        try:
            w = getattr(event, "widget", None)
            return w is not None and w.winfo_toplevel() is self
        except Exception:
            return False

    def _on_global_keypress(self, event):
        """Supports Ctrl/Cmd+... shortcuts including Greek keyboard layout (without NumLock/AltGr conflicts)."""
        prim_mask = (0x4 | 0x8) if IS_MAC else 0x4
        alt_mask  = 0x20000 if IS_WINDOWS else (0x10 if IS_MAC else (0x8 | 0x80))
        if not (event.state & prim_mask) or (event.state & alt_mask):
            return
        ks_low = (event.keysym or "").lower()
        kc = getattr(event, "keycode", 0)
        in_main = self._event_in_main(event)

        # Ctrl/Cmd+F / Ctrl/Cmd+L (Focus search — main window only)
        if in_main and (ks_low in ("f", "l", "greek_phi", "greek_lamda") or (IS_WINDOWS and kc in (70, 76))):
            self._focus_search()
            return "break"

        # Ctrl/Cmd+Q (Quit — main window only, supports Greek layout without AZERTY conflict)
        is_latin_other = (len(ks_low) == 1 and "a" <= ks_low <= "z" and ks_low != "q")
        if in_main and (
            ks_low in ("q", "greek_semicolon")
            or (IS_WINDOWS and kc == 81)
            or (IS_LINUX and kc == 24 and not is_latin_other)
        ):
            self._on_close()
            return "break"

        # Ctrl/Cmd+A/C/V/X (Greek layout + consistent Select All / Cut / Copy / Paste) for any tk.Entry
        if isinstance(event.widget, tk.Entry):
            entry = event.widget
            if ks_low in ("a", "greek_alpha") or (IS_WINDOWS and kc == 65):
                entry.select_range(0, "end")
                entry.icursor("end")
                return "break"
            if ks_low in (("c", "greek_psi") if IS_MAC else ("greek_psi",)) or (IS_WINDOWS and kc == 67 and ks_low != "c"):
                try:
                    self._copy_to_clipboard(entry.selection_get())
                except Exception:
                    pass
                return "break"
            if ks_low in (("v", "greek_omega") if IS_MAC else ("greek_omega",)) or (IS_WINDOWS and kc == 86 and ks_low != "v"):
                try:
                    txt = self.clipboard_get().replace("\r\n", " ").replace("\n", " ").replace("\r", " ")
                    try:
                        entry.delete("sel.first", "sel.last")
                    except Exception:
                        pass
                    entry.insert("insert", txt)
                except Exception:
                    pass
                return "break"
            if ks_low in (("x", "greek_chi") if IS_MAC else ("greek_chi",)) or (IS_WINDOWS and kc == 88 and ks_low != "x"):
                try:
                    self._copy_to_clipboard(entry.selection_get())
                    entry.delete("sel.first", "sel.last")
                except Exception:
                    pass
                return "break"

    # ── Popup & Context Menu Management ───────────────────────────────────────

    def _register_popup(self, check_outside_fn, force_close_fn, ignore_serial=None):
        self._close_active_popup()
        self._active_popup = (check_outside_fn, force_close_fn, ignore_serial)

    def _unregister_popup(self, check_outside_fn):
        if self._active_popup and self._active_popup[0] is check_outside_fn:
            self._active_popup = None

    def _on_app_focus_out(self, _event=None):
        if self._closing:
            return
        def _check():
            if self._closing:
                return
            try:
                if self.focus_get() is None:
                    self._close_active_popup()
                    if hasattr(self, "status") and self.status:
                        self.status._hide_tip()
            except Exception:
                pass
        self.after_idle(_check)

    def _on_app_unmap(self, event=None):
        if event is not None and event.widget is not self:
            return
        self._close_active_popup()
        try:
            if hasattr(self, "status") and self.status:
                self.status._hide_tip()
        except Exception:
            pass

    def _set_search_proc(self, proc):
        with self._search_proc_lock:
            self._search_proc = proc

    def _cancel_search_proc(self):
        with self._search_proc_lock:
            proc = self._search_proc
            self._search_proc = None
        if proc is not None:
            threading.Thread(target=_terminate_proc, args=(proc,), daemon=True).start()

    def _cancel_and_bump_req(self):
        with self._search_proc_lock:
            self._req_id += 1
            req_id = self._req_id
            proc = self._search_proc
            self._search_proc = None
        if proc is not None:
            threading.Thread(target=_terminate_proc, args=(proc,), daemon=True).start()
        return req_id

    def _is_window_maximized(self):
        try:
            if self.state() == "zoomed":
                return True
        except Exception:
            pass
        if IS_LINUX:
            try:
                return bool(self.attributes("-zoomed"))
            except Exception:
                pass
        return False

    def _apply_maximized_state(self):
        if self._closing:
            return
        try:
            if IS_WINDOWS:
                self.state("zoomed")
            elif IS_LINUX:
                self.attributes("-zoomed", True)
        except Exception:
            pass

    def _register_hover_tooltip(self, tip_obj):
        prev = self._active_hover_tooltip
        if prev is not None and prev is not tip_obj:
            self._active_hover_tooltip = None
            try:
                prev._hide_win()
            except Exception:
                pass
        self._active_hover_tooltip = tip_obj

    def _unregister_hover_tooltip(self, tip_obj):
        if self._active_hover_tooltip is tip_obj:
            self._active_hover_tooltip = None

    def _close_hover_tooltip(self):
        prev = self._active_hover_tooltip
        self._active_hover_tooltip = None
        if prev is not None:
            try:
                prev._hide_win()
            except Exception:
                pass

    def _close_active_popup(self):
        self._close_hover_tooltip()
        if self._active_popup is not None:
            close_fn = self._active_popup[1]
            self._active_popup = None
            try:
                close_fn()
            except Exception:
                pass

    def _copy_to_clipboard(self, text):
        """Reliable clipboard copy (Linux X11/Wayland & Windows) that persists after app exit."""
        if not text:
            return
        try:
            self.clipboard_clear()
            self.clipboard_append(text)
            if not IS_WINDOWS and not IS_MAC:
                try:
                    self.clipboard_clear(selection="PRIMARY")
                    self.clipboard_append(text, selection="PRIMARY")
                except Exception:
                    pass
            self.update_idletasks()
        except Exception:
            pass

        if not IS_WINDOWS:
            data = text.encode("utf-8", errors="ignore")
            cmds = []
            if IS_MAC:
                if shutil.which("pbcopy"):
                    cmds.append(["pbcopy"])
            else:
                if (IS_WAYLAND or os.environ.get("WAYLAND_DISPLAY")) and shutil.which("wl-copy"):
                    cmds.append(["wl-copy"])
                if shutil.which("xclip"):
                    cmds.append(["xclip", "-selection", "clipboard"])
                elif shutil.which("xsel"):
                    cmds.append(["xsel", "--clipboard", "--input"])

            def _sync_external():
                for cmd in cmds:
                    p = None
                    try:
                        p = subprocess.Popen(
                            cmd,
                            stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL,
                            env=_clean_system_env(),
                            start_new_session=True,
                        )
                        if p.stdin:
                            try:
                                p.stdin.write(data)
                            finally:
                                p.stdin.close()
                        try:
                            rc = p.wait(timeout=1.5)
                        except subprocess.TimeoutExpired:
                            # Some clipboard daemons (xclip/wl-copy) stay alive to serve the selection
                            break
                        if rc == 0:
                            break
                    except Exception:
                        if p is not None and p.poll() is None:
                            _terminate_proc(p)
                        continue

            if cmds:
                threading.Thread(target=_sync_external, daemon=True).start()

    def _on_global_click(self, event):
        serial = getattr(event, "serial", None)
        self._last_click_serial = serial
        if self._active_popup is not None:
            check_fn, _, ignore_serial = self._active_popup
            if ignore_serial is not None and serial == ignore_serial:
                return
            try:
                check_fn(event)
            except Exception:
                self._active_popup = None

    # ── Preferences (Atomic Save) ─────────────────────────────────────────────

    def _config_path(self):
        if IS_WINDOWS:
            base = os.environ.get("APPDATA") or os.path.expanduser("~")
            cfg_dir = os.path.join(base, "JKTFreePlayer")
        elif IS_MAC:
            cfg_dir = os.path.join(os.path.expanduser("~"), "Library", "Application Support", "JKTFreePlayer")
        else:
            base = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
            cfg_dir = os.path.join(base, "JKTFreePlayer")
        os.makedirs(cfg_dir, exist_ok=True)
        return os.path.join(cfg_dir, "prefs.json")

    def _load_prefs(self):
        try:
            with open(self._config_path(), "r", encoding="utf-8") as f:
                prefs = json.load(f)
            if not isinstance(prefs, dict):
                return
        except Exception:
            return

        try:
            self._dynamic_thumbs = bool(prefs.get("dynamic_thumbs", False))
        except Exception:
            pass
        try:
            self._columns = max(1, min(12, int(prefs.get("columns", COLUMNS))))
        except Exception:
            pass
        try:
            self._results = max(5, min(200, int(prefs.get("results", RESULTS))))
        except Exception:
            pass
        try:
            pq = prefs.get("play_quality", None)
            if pq is None:
                self._play_quality = None
            else:
                pq_int = int(pq)
                self._play_quality = pq_int if pq_int in (2160, 1440, 1080, 720, 480, 360, 240, 144) else None
        except Exception:
            pass
        try:
            self._last_ytdlp_update = max(0, int(prefs.get("last_ytdlp_update", 0)))
        except Exception:
            pass
        try:
            self._last_deno_update = max(0, int(prefs.get("last_deno_update", 0)))
        except Exception:
            pass
        dl_dir = prefs.get("download_dir")
        if isinstance(dl_dir, str) and dl_dir.strip():
            self._download_dir = dl_dir.strip()
        sub = prefs.get("default_subtitle", "none")
        if sub in _SUB_CYCLE:
            self._default_subtitle = sub
        try:
            ww = int(prefs.get("win_w", 0))
            wh = int(prefs.get("win_h", 0))
            if ww >= 600 and wh >= 400:
                self._win_w = ww
                self._win_h = wh
        except Exception:
            pass
        try:
            self._win_maximized = bool(prefs.get("maximized", False))
        except Exception:
            pass

    def _save_prefs(self):
        tmp_path = None
        try:
            cfg_path = self._config_path()
            cfg_dir  = os.path.dirname(cfg_path)
            try:
                is_max = self._is_window_maximized()
                self._win_maximized = is_max
                if not is_max:
                    cur_w = self.winfo_width()
                    cur_h = self.winfo_height()
                    if cur_w >= 600 and cur_h >= 400:
                        self._win_w = cur_w
                        self._win_h = cur_h
            except Exception:
                pass
            prefs = {
                "dynamic_thumbs":    self._dynamic_thumbs,
                "columns":           self._columns,
                "results":           self._results,
                "play_quality":      self._play_quality,
                "last_ytdlp_update": self._last_ytdlp_update,
                "last_deno_update":  self._last_deno_update,
                "download_dir":      self._download_dir,
                "default_subtitle":  self._default_subtitle,
                "win_w":             self._win_w,
                "win_h":             self._win_h,
                "maximized":         self._win_maximized,
            }
            fd, tmp_path = tempfile.mkstemp(prefix="prefs_", suffix=".tmp", dir=cfg_dir)
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(prefs, f, indent=2, ensure_ascii=False)
                f.flush()
                try:
                    os.fsync(f.fileno())
                except Exception:
                    pass
            _safe_replace(tmp_path, cfg_path)
            tmp_path = None
        except Exception as exc:
            _LOG.warning("Failed saving preferences: %s", exc)
            if tmp_path and os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except Exception:
                    pass

    def _ui_call(self, fn):
        """Safely schedules a callback on the main thread (ignored if the app is closing)."""
        if self._closing:
            return
        try:
            self.after(0, lambda: (not self._closing) and fn())
        except Exception:
            pass

    def _on_close(self):
        if self._closing:
            return
        if not self._sig_closed:
            with self._dl_lock:
                active_dl = sum(1 for e in self._active_downloads.values() if not e.get("cancelled"))
            if active_dl > 0:
                try:
                    ok_exit = messagebox.askyesno(
                        "Active Downloads",
                        f"There {'is 1 active download' if active_dl == 1 else f'are {active_dl} active downloads'} in progress.\n"
                        "Closing the application will cancel active downloads.\n\n"
                        "Are you sure you want to exit?",
                        parent=self,
                    )
                except Exception:
                    ok_exit = True
                if not ok_exit:
                    return
        self._closing = True
        self._render_gen += 1
        with self._search_proc_lock:
            self._req_id += 1
        with _YTDLP_COND:
            _YTDLP_COND.notify_all()

        self._save_prefs()

        try:
            self.withdraw()
        except Exception:
            pass

        try:
            self._cancel_search_proc()
        except Exception:
            pass
        try:
            self._cancel_downloads(silent=True)
        except Exception:
            pass
        try:
            _terminate_all_procs()
        except Exception:
            pass
        try:
            _cleanup_all_temps()
        except Exception:
            pass

        try:
            self._close_active_popup()
        except Exception:
            pass
        try:
            if hasattr(self, "status") and self.status:
                self.status.close()
        except Exception:
            pass
        try:
            self._close_donate()
        except Exception:
            pass
        try:
            self._close_about()
        except Exception:
            pass

        if self._resize_after_id:
            try:
                self.after_cancel(self._resize_after_id)
            except Exception:
                pass
            self._resize_after_id = None

        try:
            self._thumb_pool.shutdown(wait=False, cancel_futures=True)
        except TypeError:
            try:
                self._thumb_pool.shutdown(wait=False)
            except Exception:
                pass
        except Exception:
            pass

        self._close_http_sessions()

        try:
            self.quit()
        except Exception:
            pass
        try:
            self.destroy()
        except Exception:
            pass

        if self._exit_on_close:
            try:
                if sys.stdout:
                    sys.stdout.flush()
                if sys.stderr:
                    sys.stderr.flush()
            except Exception:
                pass

    # ── Application Icon ──────────────────────────────────────────────────────

    def _load_icon(self):
        try:
            self._icon_ref = tk.PhotoImage(data=_ICON_B64_64)
            self.iconphoto(True, self._icon_ref)
            self._topbar_icon = tk.PhotoImage(data=_ICON_B64_32)

            if IS_WINDOWS:
                ico_applied = False
                for base in _app_base_dirs():
                    ico_path = os.path.join(base, "JKTFreePlayer.ico")
                    if os.path.isfile(ico_path):
                        try:
                            self.iconbitmap(default=ico_path)
                            ico_applied = True
                        except Exception:
                            pass
                        break
                if not ico_applied and getattr(sys, "frozen", False) and os.path.isfile(sys.executable):
                    try:
                        self.iconbitmap(default=sys.executable)
                    except Exception:
                        pass
        except Exception as exc:
            _LOG.warning("Icon load error: %s", exc)

    # ── Pro UI Setup ─────────────────────────────────────────────────────────

    def _setup_ui(self):
        b1_h  = self._px(64)
        b1_cy = b1_h // 2
        self._bar1 = GradientBar(
            self, self.renderer, height=b1_h,
            top_hex=BAR1_TOP, bot_hex=BAR1_BOT,
            top_line="#2f3545", bot_line="#222733", glow=True,
        )
        self._bar1.pack(fill="x")

        if self._topbar_icon:
            self._bar1.create_image(self._px(16), b1_cy, anchor="w", image=self._topbar_icon)

        brand_font = tkfont.Font(family=self.ui_font, size=12, weight="bold")
        sub_font   = tkfont.Font(family=self.ui_font, size=7, weight="bold")
        icon_w     = self._topbar_icon.width() if self._topbar_icon else 0
        brand_x    = (self._px(16) + icon_w + self._px(8)) if self._topbar_icon else self._px(18)
        jkt_w      = brand_font.measure("JKT")
        fp_x       = brand_x + jkt_w + max(2, self._px(3))
        fp_w       = brand_font.measure("FreePlayer")
        sub_txt    = f"MEDIA · v{__version__}"
        sub_w      = sub_font.measure(sub_txt)
        brand_end  = max(fp_x + fp_w, brand_x + sub_w)

        self._bar1.create_text(
            brand_x, int(round(b1_h * 0.39)), text="JKT", fill="#ffffff",
            font=brand_font, anchor="w",
        )
        self._bar1.create_text(
            fp_x, int(round(b1_h * 0.39)), text="FreePlayer", fill=CLR_ACCENT,
            font=brand_font, anchor="w",
        )
        self._bar1.create_text(
            brand_x, int(round(b1_h * 0.69)), text=sub_txt, fill=CLR_MUTED,
            font=sub_font, anchor="w",
        )

        sb_h = self._px(38)
        sy   = max(4, (b1_h - sb_h) // 2)
        search_left_x = max(self._px(204), brand_end + self._px(18))

        self._search_bar = GlassSearchBar(
            self._bar1, self.renderer, self.query, self.search, self.ui_font,
            width=self._px(420), height=sb_h, backdrop_grad=self._bar1.backdrop_spec(sy),
            px_fn=self._px,
        )
        self._search_win = self._bar1.create_window(search_left_x, b1_cy, anchor="w", window=self._search_bar)
        self._bind_search_context_menu(self._search_bar.entry)

        sbtn_font = tkfont.Font(family=self.ui_font, size=10, weight="bold")
        sbtn_w = max(self._px(96), sbtn_font.measure("Search") + self._px(36))
        sbtn_h = self._px(36)
        self._search_btn = GlassButton(
            self._bar1, self.renderer, text="Search",
            command=self.search, width=sbtn_w, height=sbtn_h, radius=sbtn_h // 2,
            style="accent", font=sbtn_font,
            backdrop_grad=self._bar1.backdrop_spec(max(4, (b1_h - sbtn_h) // 2)),
        )
        self._search_btn_win = self._bar1.create_window(
            search_left_x + self._px(430), b1_cy, anchor="w", window=self._search_btn,
        )

        def _layout_bar1(w=None):
            if self._closing:
                return
            if w is None:
                w = max(self._bar1.winfo_width(), self._bar1._last_w or self._px(1020))
            left_x     = search_left_x
            btn_w      = sbtn_w
            gap        = self._px(10)
            pad_r      = self._px(16)
            status_gap = self._px(14)

            min_sb = self._px(200)
            max_sb = self._px(440)
            avail = max(min_sb + btn_w + gap + self._px(140), w - left_x - pad_r)
            reserved_status = max(self._px(220), int((avail - btn_w - gap - status_gap) * 0.36))
            sb_w = max(min_sb, min(max_sb, avail - btn_w - gap - status_gap - reserved_status))

            self._search_bar.resize_width(sb_w)
            self._bar1.coords(self._search_win, left_x, b1_cy)
            btn_x = left_x + sb_w + gap
            self._bar1.coords(self._search_btn_win, btn_x, b1_cy)

            status_max_w = max(self._px(140), (w - pad_r) - (btn_x + btn_w + status_gap))
            self.status.set_anchor(w - pad_r, b1_cy, max_w=status_max_w)

        # Decoupled from on_change: prevents Search Bar jitter during progress updates
        self.status = StatusBadge(
            self._bar1, self.renderer, self.ui_font,
            on_change=None,
        )
        self._bar1.set_resize_callback(_layout_bar1)

        b2_h  = self._px(44)
        b2_cy = b2_h // 2
        btn_h = self._px(28)
        b2_y  = max(2, (b2_h - btn_h) // 2)
        btn_r = max(7, self._px(8))
        self._bar2 = GradientBar(
            self, self.renderer, height=b2_h,
            top_hex=BAR2_TOP, bot_hex=BAR2_BOT,
            top_line="#1a1e27", bot_line="#1d222e", glow=False,
        )
        self._bar2.pack(fill="x")

        b2_spec  = self._bar2.backdrop_spec(b2_y)
        f9_bold  = tkfont.Font(family=self.ui_font, size=9, weight="bold")
        f8_bold  = tkfont.Font(family=self.ui_font, size=8, weight="bold")
        pad_btn  = self._px(22)
        gap_sm   = self._px(6)
        div_pad  = self._px(8)
        cur_x    = self._px(16)

        def _place_b2(widget, w_px):
            nonlocal cur_x
            self._bar2.create_window(cur_x, b2_cy, anchor="w", window=widget)
            cur_x += w_px + gap_sm

        def _div_b2():
            nonlocal cur_x
            cur_x += div_pad - gap_sm
            self._bar2.create_line(
                cur_x, max(6, b2_y + 3), cur_x, min(b2_h - 6, b2_y + btn_h - 3),
                fill="#262c3a",
            )
            cur_x += div_pad

        back_w = max(self._px(76), f9_bold.measure("← Back") + pad_btn)
        self.back_btn = GlassButton(
            self._bar2, self.renderer, text="← Back",
            command=self._go_back, width=back_w, height=btn_h, radius=btn_r,
            style="glass", font=f9_bold,
            backdrop_grad=b2_spec,
        )
        self.back_btn.set_state("disabled")
        _place_b2(self.back_btn, back_w)

        fwd_w = max(self._px(90), f9_bold.measure("Forward →") + pad_btn)
        self.fwd_btn = GlassButton(
            self._bar2, self.renderer, text="Forward →",
            command=self._go_forward, width=fwd_w, height=btn_h, radius=btn_r,
            style="glass", font=f9_bold,
            backdrop_grad=b2_spec,
        )
        self.fwd_btn.set_state("disabled")
        _place_b2(self.fwd_btn, fwd_w)

        _div_b2()

        mode_lbl = "⊞ Dynamic" if self._dynamic_thumbs else "⊟ Static"
        mode_fg  = CLR_ACCENT if self._dynamic_thumbs else CLR_SUBTEXT
        mode_w = max(
            self._px(90),
            f8_bold.measure("⊞ Dynamic") + pad_btn,
            f8_bold.measure("⊟ Static") + pad_btn,
        )
        self._thumb_mode_btn = GlassButton(
            self._bar2, self.renderer, text=mode_lbl,
            command=self._toggle_thumb_mode, width=mode_w, height=btn_h, radius=btn_r,
            style="glass", font=f8_bold,
            backdrop_grad=b2_spec,
        )
        self._thumb_mode_btn.set_text(mode_lbl, fg=mode_fg)
        _place_b2(self._thumb_mode_btn, mode_w)

        cols_w = max(self._px(112), f8_bold.measure("COLS") + self._px(82))
        self._cols_stepper = GlassStepper(
            self._bar2, self.renderer, label="COLS",
            value=self._columns, min_val=1, max_val=12, step=1,
            on_change=self._on_cols_change, ui_font=self.ui_font,
            width=cols_w, height=btn_h, backdrop_grad=b2_spec,
        )
        _place_b2(self._cols_stepper, cols_w)

        res_w = max(self._px(116), f8_bold.measure("RES") + self._px(88))
        self._res_stepper = GlassStepper(
            self._bar2, self.renderer, label="RES",
            value=self._results, min_val=5, max_val=200, step=5,
            on_change=self._on_res_change, ui_font=self.ui_font,
            width=res_w, height=btn_h, backdrop_grad=b2_spec,
        )
        _place_b2(self._res_stepper, res_w)

        _div_b2()

        save_w = max(self._px(76), f8_bold.measure("Save") + pad_btn)
        self._save_dir_btn = GlassButton(
            self._bar2, self.renderer, text="Save",
            command=self._choose_download_dir, width=save_w, height=btn_h, radius=btn_r,
            style="glass", font=f8_bold,
            backdrop_grad=b2_spec,
        )
        _place_b2(self._save_dir_btn, save_w)
        SimpleTooltip(
            self._save_dir_btn,
            lambda: f"Download folder:\n{self._download_dir}",
            self,
        )

        sub_lbl = _SUB_LABELS.get(self._default_subtitle, "💬 OFF")
        sub_fg  = CLR_ACCENT if self._default_subtitle != "none" else CLR_SUBTEXT
        sub_w = max(
            self._px(76),
            *(f8_bold.measure(v) + pad_btn for v in _SUB_LABELS.values()),
        )
        self._sub_toggle_btn = GlassButton(
            self._bar2, self.renderer, text=sub_lbl,
            command=self._cycle_default_subtitle, width=sub_w, height=btn_h, radius=btn_r,
            style="glass", font=f8_bold,
            backdrop_grad=b2_spec,
        )
        self._sub_toggle_btn.set_text(sub_lbl, fg=sub_fg)
        _place_b2(self._sub_toggle_btn, sub_w)
        SimpleTooltip(
            self._sub_toggle_btn,
            lambda: "Default subtitles for quick ⬇ MP4 click (OFF / EL / EN)",
            self,
        )

        stop_w = max(self._px(68), f8_bold.measure("✕ Stop") + pad_btn)
        self._stop_dl_btn = GlassButton(
            self._bar2, self.renderer, text="✕ Stop",
            command=self._cancel_downloads, width=stop_w, height=btn_h, radius=btn_r,
            style="danger", font=f8_bold,
            backdrop_grad=b2_spec,
        )
        self._stop_dl_btn.set_state("disabled")
        _place_b2(self._stop_dl_btn, stop_w)
        SimpleTooltip(self._stop_dl_btn, lambda: "Cancel active downloads", self)

        donate_w = max(self._px(104), f8_bold.measure("♥ Support") + pad_btn)
        self._donate_btn = GlassButton(
            self._bar2, self.renderer, text="♥ Support",
            command=self._open_donate, width=donate_w, height=btn_h, radius=btn_r,
            style="donate", font=f8_bold,
            backdrop_grad=b2_spec,
        )
        SimpleTooltip(
            self._donate_btn,
            lambda: "Optionally support JKT FreePlayer development",
            self,
        )

        about_w = max(self._px(80), f9_bold.measure("ⓘ About") + pad_btn)
        self._about_btn = GlassButton(
            self._bar2, self.renderer, text="ⓘ About",
            command=self._show_about, width=about_w, height=btn_h, radius=btn_r,
            style="subtle", font=f9_bold,
            backdrop_grad=b2_spec,
        )
        right_gap = self._px(8)
        min_about_x = cur_x + donate_w + right_gap + about_w + self._px(10)
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        max_allowed_w = max(640, sw - 24)
        eff_about_x = min(min_about_x, max_allowed_w - self._px(8))
        init_about_x = max(eff_about_x, min(max_allowed_w - self._px(12), self._px(900)))
        self._donate_win_id = self._bar2.create_window(
            init_about_x - about_w - right_gap,
            b2_cy, anchor="e", window=self._donate_btn,
        )
        self._about_win_id = self._bar2.create_window(
            init_about_x,
            b2_cy, anchor="e", window=self._about_btn,
        )

        def _layout_bar2(w):
            ax = max(eff_about_x, w - self._px(14))
            self._bar2.coords(self._about_win_id, ax, b2_cy)
            self._bar2.coords(self._donate_win_id, ax - about_w - right_gap, b2_cy)

        self._bar2.set_resize_callback(_layout_bar2)

        # Ensures ♥ Support & ⓘ About are never clipped at any font/DPI
        dyn_min_w = min(max_allowed_w, max(self._px(900), eff_about_x + self._px(12)))
        dyn_min_h = min(sh - 60, self._px(500))
        self.minsize(dyn_min_w, dyn_min_h)
        try:
            cur_geo_w = self._win_w or max(self._px(1020), self._columns * 252 + 34)
            if cur_geo_w < dyn_min_w and not self._win_maximized:
                cur_geo_h = max(dyn_min_h, min(sh - 60, self._win_h or min(int(sh * 0.80), self._px(840))))
                gx = max(0, (sw - dyn_min_w) // 2)
                gy = max(0, (sh - cur_geo_h) // 2)
                self.geometry(f"{dyn_min_w}x{cur_geo_h}+{gx}+{gy}")
        except Exception:
            pass

        container = tk.Frame(self, bg=BG_CANVAS)
        container.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(
            container, bg=BG_CANVAS, highlightthickness=0, bd=0,
            yscrollincrement=max(16, self._px(24)),
        )
        self._scrollbar = GlassScrollbar(container, command=self.canvas.yview, width=10)
        self.canvas.configure(yscrollcommand=self._scrollbar.set)

        self._scrollbar.pack(side="right", fill="y", padx=(0, 3), pady=4)
        self.canvas.pack(side="left", fill="both", expand=True)

        self.frame = tk.Frame(self.canvas, bg=BG_CANVAS)
        self._win_id = self.canvas.create_window((0, 0), window=self.frame, anchor="nw")

        self.frame.bind("<Configure>", lambda e: self.canvas.configure(
            scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", self._on_canvas_resize)

        def _should_scroll_canvas(event):
            w = getattr(event, "widget", None)
            if w is None:
                return True
            if isinstance(w, (GlassStepper, tk.Text)):
                return False
            try:
                if w.winfo_toplevel() is not self:
                    return False
            except Exception:
                return False
            return True

        def _scroll_units(event, units):
            if not _should_scroll_canvas(event):
                return
            top, bot = self.canvas.yview()
            if top <= 0.0 and bot >= 1.0:
                return
            self._close_hover_tooltip()
            self.canvas.yview_scroll(units, "units")

        self.canvas.bind_all("<Button-4>", lambda e: _scroll_units(e, -3))
        self.canvas.bind_all("<Button-5>", lambda e: _scroll_units(e, 3))

        def _on_mousewheel(e):
            if not _should_scroll_canvas(e):
                return
            if e.delta:
                if IS_MAC:
                    step = -1 if e.delta > 0 else 1
                    _scroll_units(e, step * 2)
                    return
                now = time.monotonic()
                if now - self._wheel_last_ts > 0.25:
                    self._wheel_accum = 0.0
                self._wheel_last_ts = now
                self._wheel_accum += e.delta
                if abs(self._wheel_accum) >= 120:
                    notches = int(self._wheel_accum / 120)
                    self._wheel_accum -= notches * 120
                    _scroll_units(e, -notches * 3)

        self.canvas.bind_all("<MouseWheel>", _on_mousewheel)

    def _choose_download_dir(self):
        self._close_active_popup()
        initial = self._download_dir if os.path.isdir(self._download_dir) else os.path.expanduser("~")
        dlg = GlassFolderDialog(self, initialdir=initial)
        chosen = dlg.result
        if chosen:
            self._download_dir = os.path.normpath(chosen)
            self._save_prefs()
            self.status.config(text=f"✓ Saving to → {self._download_dir}", folder=self._download_dir)

    def _cycle_default_subtitle(self):
        idx = _SUB_CYCLE.index(self._default_subtitle) if self._default_subtitle in _SUB_CYCLE else 0
        self._default_subtitle = _SUB_CYCLE[(idx + 1) % len(_SUB_CYCLE)]
        self._save_prefs()
        lbl = _SUB_LABELS[self._default_subtitle]
        fg  = CLR_ACCENT if self._default_subtitle != "none" else CLR_SUBTEXT
        self._sub_toggle_btn.set_text(lbl, fg=fg)

    def _bind_search_context_menu(self, entry):
        """Dark-glass right-click context menu for the search entry."""
        ctx_menu = tk.Menu(
            entry, tearoff=0,
            bg=CLR_POPUP_BG, fg=CLR_TEXT,
            activebackground=CLR_POPUP_HOVER,
            activeforeground=CLR_ACCENT,
            font=(self.ui_font, 9),
            relief="flat", bd=1,
        )

        saved_sel = [None, None]

        def _save_selection():
            try:
                saved_sel[0] = entry.index("sel.first")
                saved_sel[1] = entry.index("sel.last")
            except Exception:
                saved_sel[0] = saved_sel[1] = None

        def _restore_focus_and_sel():
            entry.focus_force()
            if saved_sel[0] is not None:
                try:
                    entry.select_range(saved_sel[0], saved_sel[1])
                    entry.icursor(saved_sel[1])
                except Exception:
                    pass

        def _close_ctx_menu():
            self._unregister_popup(_on_click_outside_ctx)
            try:
                ctx_menu.unpost()
            except Exception:
                pass

        def _on_click_outside_ctx(event):
            try:
                wx, wy = ctx_menu.winfo_rootx(), ctx_menu.winfo_rooty()
                if wx <= event.x_root <= wx + ctx_menu.winfo_width() and wy <= event.y_root <= wy + ctx_menu.winfo_height():
                    return
            except Exception:
                pass
            _close_ctx_menu()

        def _ctx_copy():
            self._unregister_popup(_on_click_outside_ctx)
            _restore_focus_and_sel()
            try:
                text = entry.selection_get()
                self._copy_to_clipboard(text)
            except Exception:
                pass

        def _ctx_paste():
            self._unregister_popup(_on_click_outside_ctx)
            entry.focus_force()
            try:
                text = self.clipboard_get().replace("\r\n", " ").replace("\n", " ").replace("\r", " ")
                if saved_sel[0] is not None:
                    try:
                        entry.delete(saved_sel[0], saved_sel[1])
                        entry.icursor(saved_sel[0])
                    except Exception:
                        pass
                entry.insert(entry.index("insert"), text)
            except Exception:
                pass

        def _ctx_cut():
            self._unregister_popup(_on_click_outside_ctx)
            _restore_focus_and_sel()
            try:
                text = entry.selection_get()
                self._copy_to_clipboard(text)
                entry.delete(saved_sel[0], saved_sel[1])
            except Exception:
                pass

        def _ctx_select_all():
            self._unregister_popup(_on_click_outside_ctx)
            entry.focus_force()
            entry.select_range(0, "end")
            entry.icursor("end")

        def _ctx_paste_and_search():
            _ctx_paste()
            self.after(50, self.search)

        def _ctx_delete_all():
            self._unregister_popup(_on_click_outside_ctx)
            entry.focus_force()
            self.query.set("")
            entry.icursor(0)

        ctx_menu.add_command(label="Copy",                    command=_ctx_copy)
        ctx_menu.add_command(label="Paste",                   command=_ctx_paste)
        ctx_menu.add_command(label="Cut",                     command=_ctx_cut)
        ctx_menu.add_separator()
        ctx_menu.add_command(label="Select All",              command=_ctx_select_all)
        ctx_menu.add_separator()
        ctx_menu.add_command(label="Paste & Search",  command=_ctx_paste_and_search)
        ctx_menu.add_command(label="Clear All",              command=_ctx_delete_all)

        def _show_ctx_menu(event):
            self._close_active_popup()
            _save_selection()
            entry.focus_set()
            if IS_WINDOWS or IS_MAC:
                try:
                    ctx_menu.tk_popup(event.x_root, event.y_root)
                finally:
                    try:
                        ctx_menu.grab_release()
                    except Exception:
                        pass
            else:
                ctx_menu.post(event.x_root, event.y_root)
                ctx_menu.grab_release()
                self.after(50, lambda: self._register_popup(_on_click_outside_ctx, _close_ctx_menu))

        entry.bind("<Button-3>", _show_ctx_menu)
        if IS_MAC:
            entry.bind("<Button-2>", _show_ctx_menu)

    # ── Welcome Screen (Obsidian Glass Welcome Panel) ────────────────────────

    def _show_welcome(self):
        self._close_active_popup()
        for w in self.frame.winfo_children():
            w.destroy()
        self.canvas.itemconfig(self._win_id, anchor="n", width=0)
        self.canvas.coords(self._win_id, self._canvas_w() // 2, 0)
        self.canvas.yview_moveto(0)

        px = self._px
        f_title = tkfont.Font(family=self.ui_font, size=20, weight="bold")
        f_sub   = tkfont.Font(family=self.ui_font, size=10)
        f_hkey  = tkfont.Font(family=self.ui_font, size=9, weight="bold")
        f_hdesc = tkfont.Font(family=self.ui_font, size=8)

        sub_txt = "Search, stream in 4K/HD with mpv & download MP4 / MP3"
        hints = [
            ("Ctrl+F",  "Focus search"),
            ("Hover ⬇", "MP4 quality / MP3 bitrate"),
            ("Alt+←/→", "History navigation"),
        ]
        col_w = max(px(168), *(max(f_hkey.measure(k), f_hdesc.measure(d)) + px(22) for k, d in hints))
        panel_w = max(px(540), f_sub.measure(sub_txt) + px(64), col_w * len(hints) + px(40))
        icon_h = self._icon_ref.height() if self._icon_ref else 0
        title_lh = f_title.metrics("linespace")
        sub_lh   = f_sub.metrics("linespace")
        hkey_lh  = f_hkey.metrics("linespace")
        hdesc_lh = f_hdesc.metrics("linespace")

        top_pad = px(28)
        cy = top_pad + (icon_h // 2) if self._icon_ref else px(54)
        title_y = (cy + icon_h // 2 + px(24)) if self._icon_ref else cy
        sub_y   = title_y + title_lh // 2 + sub_lh // 2 + px(10)
        sep_y   = sub_y + sub_lh // 2 + px(20)
        hkey_y  = sep_y + px(22) + hkey_lh // 2
        hdesc_y = hkey_y + hkey_lh // 2 + hdesc_lh // 2 + px(6)
        panel_h = max(px(290), hdesc_y + hdesc_lh // 2 + px(28))

        hero = tk.Canvas(self.frame, width=panel_w, height=panel_h,
                         bg=BG_CANVAS, highlightthickness=0, bd=0)
        hero.pack(pady=px(64))

        bg = self.renderer.welcome_glow(panel_w, panel_h)
        hero._bg_ref = bg
        hero.create_image(0, 0, anchor="nw", image=bg)

        if self._icon_ref:
            hero.create_image(panel_w // 2, cy, anchor="center", image=self._icon_ref)

        hero.create_text(
            panel_w // 2, title_y,
            text="JKT FreePlayer",
            fill="#ffffff",
            font=f_title,
        )
        hero.create_text(
            panel_w // 2, sub_y,
            text=sub_txt,
            fill=CLR_SUBTEXT,
            font=f_sub,
        )

        hero.create_line(px(48), sep_y, panel_w - px(48), sep_y, fill="#272e3d")

        step_x = panel_w / len(hints)
        for idx, (key_txt, desc) in enumerate(hints):
            hx = int(round(step_x * (idx + 0.5)))
            hero.create_text(hx, hkey_y, text=key_txt, fill=CLR_ACCENT,
                             font=f_hkey, anchor="center")
            hero.create_text(hx, hdesc_y, text=desc, fill=CLR_MUTED,
                             font=f_hdesc, anchor="center")

    # ── Toolbar Settings Callbacks ───────────────────────────────────────────

    def _on_cols_change(self, val):
        self._columns = val
        self._save_prefs()
        if self._videos and self._is_grid_page():
            self._render_grid(self._videos, preserve_scroll=True)

    def _on_res_change(self, val):
        self._results = val
        self._save_prefs()

    def _toggle_thumb_mode(self):
        self._dynamic_thumbs = not self._dynamic_thumbs
        self._save_prefs()
        if self._dynamic_thumbs:
            self._thumb_mode_btn.set_text("⊞ Dynamic", fg=CLR_ACCENT)
        else:
            self._thumb_mode_btn.set_text("⊟ Static", fg=CLR_SUBTEXT)
        if self._videos and self._is_grid_page():
            self._render_grid(self._videos, preserve_scroll=True)

    def _is_grid_page(self):
        return bool(
            self._current_page
            and self._current_page.get("type") in ("search", "channel_videos")
        )

    # ── About Modal (Pro Glass) ──────────────────────────────────────────────

    def _close_donate(self):
        if self._donate_win:
            try:
                if self._donate_win.winfo_exists():
                    self._donate_win._close()
            except Exception:
                pass
        self._donate_win = None

    def _open_donate(self, parent=None):
        if self._donate_win and self._donate_win.winfo_exists():
            self._donate_win.lift()
            self._donate_win.focus_force()
            return
        raw_url = (DONATE_URL or "").strip()
        valid_url = raw_url if raw_url.lower().startswith(("http://", "https://")) else ""
        self._donate_win = GlassDonateDialog(self, parent=parent or self, donate_url=valid_url)

    def _close_about(self):
        if self._about_win:
            try:
                if self._about_win.winfo_exists():
                    try:
                        self._about_win.grab_release()
                    except Exception:
                        pass
                    self._about_win.destroy()
            except Exception:
                pass
        self._about_win = None

    def _show_about(self):
        if self._about_win and self._about_win.winfo_exists():
            self._about_win.lift()
            self._about_win.focus_force()
            return

        win = tk.Toplevel(self)
        win.withdraw()
        self._about_win = win
        win.title("About JKT FreePlayer")
        win.configure(bg=BG_APP)
        win.resizable(False, False)
        win.transient(self)
        win.protocol("WM_DELETE_WINDOW", self._close_about)

        px = self._px
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()

        hdr_h = max(px(84), (self._icon_ref.height() + px(20)) if self._icon_ref else px(84))
        header = GradientBar(
            win, self.renderer, height=hdr_h,
            top_hex="#1f2532", bot_hex="#12151d",
            top_line="#364054", bot_line="#262d3d", glow=True,
        )
        header.pack(fill="x")

        if self._icon_ref:
            header.create_image(px(24), hdr_h // 2, anchor="w", image=self._icon_ref)
            tx = px(24) + self._icon_ref.width() + px(14)
        else:
            tx = px(24)
        header.create_text(tx, int(round(hdr_h * 0.36)), text="JKT FreePlayer", fill="#ffffff",
                           font=(self.ui_font, 16, "bold"), anchor="w")
        header.create_text(tx, int(round(hdr_h * 0.65)), text=f"Version {__version__}  ·  Obsidian Glass UI",
                           fill=CLR_ACCENT, font=(self.ui_font, 9, "bold"), anchor="w")

        body = tk.Frame(win, bg=BG_APP, padx=px(24), pady=px(16))
        body.pack(fill="both", expand=True)

        info_card = tk.Frame(body, bg="#141821", highlightbackground="#283042",
                             highlightthickness=1, padx=px(14), pady=px(10))
        info_card.pack(fill="x")

        def row(label, value, url=None):
            f = tk.Frame(info_card, bg="#141821")
            f.pack(fill="x", pady=px(3))
            tk.Label(f, text=label, fg=CLR_MUTED, bg="#141821",
                     font=(self.ui_font, 9, "bold"), width=12, anchor="e").pack(side="left")
            if url:
                lnk = tk.Label(f, text=value, fg=CLR_ACCENT, bg="#141821",
                               font=(self.ui_font, 9), cursor="hand2", anchor="w")
                lnk.pack(side="left", padx=(px(10), 0))
                lnk.bind("<Button-1>", lambda e, u=url: _open_url(u))
                lnk.bind("<Enter>", lambda e: lnk.config(fg=CLR_GOLD))
                lnk.bind("<Leave>", lambda e: lnk.config(fg=CLR_ACCENT))
            else:
                tk.Label(f, text=value, fg=CLR_TEXT, bg="#141821",
                         font=(self.ui_font, 9), anchor="w").pack(side="left", padx=(px(10), 0))

        row("Author",     "jktdev")
        row("Website",    "github.com/jktdev",  "https://github.com/jktdev")
        row("Copyright",  "© 2026 jktdev")

        tk.Label(body, text="License — PolyForm Noncommercial 1.0.0",
                 fg=CLR_SUBTEXT, bg=BG_APP,
                 font=(self.ui_font, 8, "bold")).pack(anchor="w", pady=(px(14), px(4)))

        lic_text = (
            "Source-available desktop media player & yt-dlp frontend licensed under the "
            "PolyForm Noncommercial License 1.0.0. Free for personal and non-commercial use; "
            "commercial use or resale is prohibited. Provided as-is WITHOUT ANY WARRANTY.\n\n"
            "Disclaimer: JKT FreePlayer is an independent graphical frontend for external tools "
            "(mpv, FFmpeg, yt-dlp, Deno). Users are solely responsible for complying with "
            "copyright laws and the terms of service of any media platform."
        )
        txt = tk.Text(
            body, height=7, wrap="word",
            bg="#11141c", fg=CLR_MUTED,
            font=(self.ui_font, 8), relief="flat",
            highlightbackground="#222836", highlightthickness=1,
            bd=0, padx=px(10), pady=px(8),
        )
        txt.insert("1.0", lic_text)
        txt.config(state="disabled")
        txt.pack(fill="x")

        lic_lnk = tk.Label(body, text="polyformproject.org/licenses/noncommercial/1.0.0",
                           fg=CLR_MUTED, bg=BG_APP,
                           font=(self.ui_font, 8), cursor="hand2")
        lic_lnk.pack(anchor="e", pady=(px(4), 0))
        lic_lnk.bind("<Button-1>",
                     lambda e: _open_url("https://polyformproject.org/licenses/noncommercial/1.0.0/"))
        lic_lnk.bind("<Enter>", lambda e: lic_lnk.config(fg=CLR_ACCENT))
        lic_lnk.bind("<Leave>", lambda e: lic_lnk.config(fg=CLR_MUTED))

        btn_row = tk.Frame(win, bg=BG_APP)
        btn_row.pack(pady=(0, px(14)))

        close_font = tkfont.Font(family=self.ui_font, size=9, weight="bold")
        close_h    = max(px(34), close_font.metrics("linespace") + px(14))
        btn_rad    = max(8, px(10))

        don_w = max(px(138), close_font.measure("♥ Support") + px(34))
        don_btn = GlassButton(
            btn_row, self.renderer, text="♥ Support",
            command=lambda: self._open_donate(parent=win),
            width=don_w, height=close_h, radius=btn_rad, style="donate",
            font=close_font, bg_hex=BG_APP,
        )
        don_btn.pack(side="left", padx=(0, px(10)))

        close_w = max(px(120), close_font.measure("Close") + px(36))
        close_btn = GlassButton(
            btn_row, self.renderer, text="Close", command=self._close_about,
            width=close_w, height=close_h, radius=btn_rad, style="glass",
            font=close_font, bg_hex=BG_APP,
        )
        close_btn.pack(side="left")

        win.update_idletasks()
        W = min(sw - 40, max(px(480), win.winfo_reqwidth()))
        H = min(sh - 60, max(px(486), win.winfo_reqheight()))
        wx = self.winfo_x() + (self.winfo_width() - W) // 2
        wy = self.winfo_y() + (self.winfo_height() - H) // 2
        wx, wy = _clamp_popup_xy(self, wx, wy, W, H)
        win.geometry(f"{W}x{H}+{wx}+{wy}")
        win.bind("<Escape>", lambda _e: self._close_about())
        _apply_windows_dark_titlebar(win)
        win.deiconify()

    # ── Dynamic Thumbnail Sizing & Resize ────────────────────────────────────

    def _canvas_w(self):
        self.update_idletasks()
        cw = self.canvas.winfo_width()
        if cw < 50:
            cw = self.winfo_width() - 26
        return cw

    def _thumb_size(self, cw=None):
        if cw is None:
            cw = self._canvas_w()
        px = self._px
        btn_min_tw = (
            max(px(30), self.font_card_link.measure("🔗") + px(12))
            + max(px(58), self.font_card_btn.measure("⬇ MP4") + px(16))
            + max(px(58), self.font_card_btn.measure("⬇ MP3") + px(16))
            + px(16)
        )
        min_tw     = max(px(166), btn_min_tw)
        card_extra = px(36)
        if self._dynamic_thumbs:
            avail = max(min_tw + card_extra, cw - CANVAS_PAD_L - CANVAS_PAD_R)
            max_fit_cols = max(1, avail // (min_tw + card_extra))
            cols = min(self._columns, max_fit_cols)
            tw   = max(min_tw, (avail - cols * card_extra) // cols)
            th   = tw * 9 // 16
        else:
            tw   = max(px(STATIC_TW), btn_min_tw)
            th   = tw * 9 // 16 if tw != STATIC_TW else STATIC_TH
            cols = max(1, (cw - px(16)) // (tw + card_extra))
        return tw, th, cols

    def _apply_frame_geometry(self, cw=None):
        if cw is None:
            cw = self._canvas_w()
        if self._dynamic_thumbs and self._videos and self._is_grid_page():
            self.canvas.itemconfig(self._win_id, anchor="nw",
                                   width=cw - CANVAS_PAD_L - CANVAS_PAD_R)
            self.canvas.coords(self._win_id, CANVAS_PAD_L, 0)
        else:
            self.canvas.itemconfig(self._win_id, anchor="n", width=0)
            self.canvas.coords(self._win_id, cw // 2, 0)

    def _schedule_resize_render(self):
        if self._resize_after_id:
            try:
                self.after_cancel(self._resize_after_id)
            except Exception:
                pass
        self._resize_after_id = self.after(180, self._run_resize_render)

    def _run_resize_render(self):
        self._resize_after_id = None
        if self._closing:
            return
        if self._videos and self._is_grid_page():
            self._render_grid(self._videos, preserve_scroll=True)

    def _on_canvas_resize(self, e):
        if not self._videos or not self._is_grid_page():
            self.canvas.coords(self._win_id, e.width // 2, 0)
            return
        tw, _th, cols = self._thumb_size(e.width)
        self._apply_frame_geometry(e.width)

        if self._dynamic_thumbs:
            if abs(tw - self._last_tw) > 5:
                self._last_tw = tw
                self._schedule_resize_render()
        else:
            if cols != self._last_cols:
                self._last_cols = cols
                self._schedule_resize_render()

    # ── Channel & History Navigation ─────────────────────────────────────────

    def _push_current_to_history(self):
        if self._current_page:
            self.history.append(self._current_page)
            if len(self.history) > MAX_HISTORY:
                del self.history[:-MAX_HISTORY]
            self.back_btn.set_state("normal")

    def _make_search_proc_hook(self, req_id):
        def _hook(proc):
            if proc is not None:
                stale = False
                with self._search_proc_lock:
                    if req_id != self._req_id or self._closing:
                        stale = True
                    else:
                        self._search_proc = proc
                if stale:
                    _terminate_proc(proc)
            else:
                with self._search_proc_lock:
                    if req_id == self._req_id:
                        self._search_proc = None
        return _hook

    def _open_channel(self, url, name, save_history=True):
        self._close_active_popup()
        req_id = self._cancel_and_bump_req()

        if save_history and self._current_page:
            self._push_current_to_history()
            self.forward_history.clear()
            self.fwd_btn.set_state("disabled")

        norm_url = _normalize_channel_url(url)
        page_info = {"type": "channel_videos", "url": norm_url, "name": name, "data": None}
        self._current_page = page_info

        self._render_gen += 1
        for w in self.frame.winfo_children():
            w.destroy()
        self.canvas.yview_moveto(0)
        self.query.set(name)
        self.status.config(text=f"📺 {name}…")
        threading.Thread(
            target=self._channel_thread,
            args=(norm_url, name, req_id, page_info),
            daemon=True,
        ).start()

    def _channel_thread(self, url, name, req_id, page_info):
        if req_id != self._req_id or self._closing:
            return
        ytdlp = find_ytdlp()
        if not ytdlp:
            self._ui_call(lambda: self._set_status_if_current(req_id, "yt-dlp missing"))
            return
        if req_id != self._req_id or self._closing:
            return
        deno = find_deno()
        ytdlp_env = _clean_system_env((ytdlp, deno), for_tool=ytdlp)

        if url:
            cmd = [
                ytdlp, "--no-colors", "--flat-playlist",
                "--playlist-end", str(self._results),
                "--dump-json", "--no-warnings", "--", url,
            ]
        else:
            cmd = [
                ytdlp, "--no-colors",
                "--flat-playlist", "--dump-json", "--no-warnings",
                "--", f"ytsearch{self._results}:{name}",
            ]

        try:
            with _YtdlpUse():
                if req_id != self._req_id or self._closing:
                    return
                r = _run_capture(cmd, timeout=40, env=ytdlp_env, proc_hook=self._make_search_proc_hook(req_id))
            videos = _extract_videos_from_json_lines(r.stdout)
            if not videos and r.returncode != 0:
                err_src = (r.stderr or "").strip() or (r.stdout or "").strip()
                err = last_error_line(err_src) if err_src else f"yt-dlp exited (code {r.returncode})"
                self._ui_call(lambda m=err: self._set_status_if_current(req_id, f"✗ {m[:55]}"))
                return
            page_info_copy = dict(page_info, data=videos)
            self._ui_call(lambda: self._show_if_current(req_id, videos, page_info_copy))
        except subprocess.TimeoutExpired:
            self._ui_call(lambda: self._set_status_if_current(req_id, "⏱ Timeout"))
        except Exception as e:
            msg = _strip_ansi(str(e))
            self._ui_call(lambda: self._set_status_if_current(req_id, msg))

    def _show_if_current(self, req_id, videos, page_info=None):
        if req_id == self._req_id:
            self._show(videos, page_info=page_info)

    def _set_status_if_current(self, req_id, text):
        if req_id == self._req_id:
            self.status.config(text=text)

    def _restore_page(self, page):
        ptype = page.get("type")
        if ptype == "search":
            self.query.set(page.get("query", ""))
            if page.get("data") is not None:
                self._show(page["data"], page_info=page)
            else:
                self.search(save_history=False)
        elif ptype == "channel":
            self._show_channel_home(page.get("url", ""), page.get("name", ""), save_history=False)
        elif ptype == "channel_videos":
            self.query.set(page.get("name", ""))
            if page.get("data") is not None:
                self._show(page["data"], page_info=page)
            else:
                self._open_channel(page.get("url", ""), page.get("name", ""), save_history=False)

    def _go_back(self):
        if not self.history:
            return
        self._close_active_popup()
        self._cancel_and_bump_req()

        if self._current_page:
            self.forward_history.append(self._current_page)
            if len(self.forward_history) > MAX_HISTORY:
                del self.forward_history[:-MAX_HISTORY]
            self.fwd_btn.set_state("normal")

        last = self.history.pop()
        self.back_btn.set_state("normal" if self.history else "disabled")
        self._restore_page(last)

    def _go_forward(self):
        if not self.forward_history:
            return
        self._close_active_popup()
        self._cancel_and_bump_req()

        if self._current_page:
            self.history.append(self._current_page)
            if len(self.history) > MAX_HISTORY:
                del self.history[:-MAX_HISTORY]
            self.back_btn.set_state("normal")

        next_page = self.forward_history.pop()
        self.fwd_btn.set_state("normal" if self.forward_history else "disabled")
        self._restore_page(next_page)

    def _show_channel_home(self, url, name, save_history=True):
        self._close_active_popup()
        self._cancel_and_bump_req()

        if save_history and self._current_page:
            self._push_current_to_history()
            self.forward_history.clear()
            self.fwd_btn.set_state("disabled")

        norm_url = _normalize_channel_url(url)
        self._current_page = {"type": "channel", "url": norm_url, "name": name}

        self._render_gen += 1
        for w in self.frame.winfo_children():
            w.destroy()

        self.canvas.itemconfig(self._win_id, anchor="n", width=0)
        self.canvas.coords(self._win_id, self._canvas_w() // 2, 0)
        self.canvas.yview_moveto(0)
        self.status.config(text=f"📺 {name}")

        px = self._px
        f_init = tkfont.Font(family=self.ui_font, size=20, weight="bold")
        f_name = tkfont.Font(family=self.ui_font, size=14, weight="bold")
        f_btn  = tkfont.Font(family=self.ui_font, size=10, weight="bold")

        btn_w = max(px(184), f_btn.measure("▶  View Videos") + px(36))
        btn_h = max(px(38), f_btn.metrics("linespace") + px(16))
        max_name_w = max(px(380), btn_w + px(120))
        disp_name = GlassCard._clamp_one_line(name, f_name, max_name_w)
        pw = max(px(460), f_name.measure(disp_name) + px(64), btn_w + px(80))

        avatar_r = max(px(28), f_init.metrics("linespace") // 2 + px(12))
        avatar_cy = px(24) + avatar_r
        name_y = avatar_cy + avatar_r + px(18) + f_name.metrics("linespace") // 2
        btn_y = name_y + f_name.metrics("linespace") // 2 + px(22) + btn_h // 2
        ph = max(px(220), btn_y + btn_h // 2 + px(28))

        card = tk.Canvas(self.frame, width=pw, height=ph, bg=BG_CANVAS,
                         highlightthickness=0, bd=0)
        card.pack(pady=px(60))

        bg = self.renderer.welcome_glow(pw, ph)
        card._bg_ref = bg
        card._font_refs = (f_init, f_name, f_btn)
        card.create_image(0, 0, anchor="nw", image=bg)

        initial = (name.strip()[:1] or "?").upper()
        cx = pw // 2
        card.create_oval(
            cx - avatar_r, avatar_cy - avatar_r,
            cx + avatar_r, avatar_cy + avatar_r,
            fill="#1d2b36", outline=CLR_ACCENT, width=2,
        )
        card.create_text(cx, avatar_cy, text=initial, fill=CLR_ACCENT, font=f_init)
        card.create_text(cx, name_y, text=disp_name, fill="#ffffff", font=f_name)

        btn = GlassButton(
            card, self.renderer, text="▶  View Videos",
            command=lambda: self._open_channel(norm_url, name, save_history=True),
            width=btn_w, height=btn_h, radius=btn_h // 2, style="accent",
            font=f_btn, bg_hex="#12161f",
        )
        card.create_window(cx, btn_y, anchor="center", window=btn)

    def _warn_mpv(self):
        if IS_WINDOWS:
            msg = (
                "mpv.exe was not found on your system.\n\n"
                "Install the required external tools via winget (Command Prompt / PowerShell):\n"
                "  • winget install mpv.net\n"
                "  • winget install yt-dlp.yt-dlp\n"
                "  • winget install Gyan.FFmpeg\n\n"
                "Alternatively, add mpv.exe, yt-dlp.exe, and ffmpeg.exe to your Windows PATH."
            )
        elif IS_MAC:
            msg = (
                "mpv was not found on your Mac.\n\n"
                "Install on macOS:\n"
                "  • Homebrew:  brew install mpv\n"
                "  • Or place mpv.app in /Applications"
            )
        else:
            msg = (
                "mpv was not found on your system.\n\n"
                "Install on Linux:\n"
                "  • Debian / Ubuntu / Mint:  sudo apt install mpv\n"
                "  • Arch / Manjaro:          sudo pacman -S mpv\n"
                "  • Fedora:                  sudo dnf install mpv\n"
                "  • Flatpak:                 flatpak install flathub io.mpv.Mpv"
            )
        messagebox.showwarning("mpv missing", msg)

    # ── yt-dlp Auto-Update (once per day) ────────────────────────────────────

    def _check_ytdlp_update(self):
        if time.time() - self._last_ytdlp_update < UPDATE_INTERVAL:
            return
        ytdlp = find_ytdlp()
        if not ytdlp:
            return
        threading.Thread(target=self._update_ytdlp_thread,
                         args=(ytdlp,), daemon=True).start()

    _BUSY_STATUS_PREFIXES = (
        "⬇ ", "⚙ ", "🔍 ", "🌐 ",
        "Searching", "🔗 Loading", "📺 ",
        "⏳ loading", "⏳ retrying", "⏳ streaming", "▶ playing",
    )

    def _is_busy_status(self):
        with self._dl_lock:
            if any(not e.get("cancelled") for e in self._active_downloads.values()):
                return True
            if time.monotonic() < self._dl_notice_until:
                return True
        with self._search_proc_lock:
            if self._search_proc is not None:
                return True
        cur = getattr(self.status, "_text", "") or ""
        return cur.startswith(self._BUSY_STATUS_PREFIXES)

    def _set_bg_status(self, text):
        if self._closing or self._is_busy_status():
            return
        self.status.config(text=text)

    def _mark_ytdlp_updated(self, ts, notify=False):
        self._last_ytdlp_update = ts
        self._save_prefs()
        if notify:
            self._set_bg_status("✓ yt-dlp updated")

    def _update_ytdlp_thread(self, ytdlp):
        ytdlp_dir = os.path.dirname(os.path.abspath(ytdlp))
        can_write = _is_dir_writable(ytdlp_dir) and (IS_WINDOWS or os.access(ytdlp, os.W_OK))
        if not can_write:
            ts = int(time.time())
            self._ui_call(lambda: self._mark_ytdlp_updated(ts, notify=False))
            return

        if not try_begin_ytdlp_update(is_closing=lambda: self._closing):
            return

        try:
            ytdlp_env = _clean_system_env((ytdlp,), for_tool=ytdlp)
            r = _run_capture([ytdlp, "-U"], timeout=60, env=ytdlp_env)
            out = f"{r.stdout}\n{r.stderr}".lower()

            old_exe = f"{ytdlp}.old"
            if os.path.isfile(old_exe):
                try:
                    os.remove(old_exe)
                except OSError:
                    pass

            if r.returncode == 0 or "installed yt-dlp with" in out:
                ts = int(time.time())
                updated = (r.returncode == 0) and (("updated yt-dlp to" in out) or ("updating to" in out))
                self._ui_call(lambda: self._mark_ytdlp_updated(ts, notify=updated))
        except Exception as exc:
            _LOG.warning("yt-dlp auto-update failed: %s", exc)
        finally:
            end_ytdlp_update()

    # ── Deno Auto-Install & Auto-Update (once per day) ──────────────────────

    def _check_deno_install(self):
        if self._closing:
            return
        threading.Thread(target=self._ensure_deno_bg_thread, daemon=True).start()

    def _ensure_deno_bg_thread(self):
        if self._closing or find_deno():
            return
        installed = ensure_deno(
            status_cb=lambda m: self._ui_call(lambda msg=m: self._set_bg_status(msg)),
            is_cancelled=lambda: self._closing,
        )
        if installed and not self._closing:
            ts = int(time.time())
            self._ui_call(lambda t=ts: (
                self._mark_deno_updated(t, notify=False),
                self._set_bg_status("✓ Deno ready"),
            ))

    def _check_deno_update(self):
        if self._closing or (time.time() - self._last_deno_update < UPDATE_INTERVAL):
            return
        installed_at = get_deno_installed_at()
        if installed_at and (time.time() - installed_at < UPDATE_INTERVAL):
            self._mark_deno_updated(int(installed_at), notify=False)
            return
        threading.Thread(target=self._update_deno_thread, daemon=True).start()

    def _mark_deno_updated(self, ts, notify=False):
        self._last_deno_update = ts
        self._save_prefs()
        if notify:
            self._set_bg_status("✓ Deno updated")

    def _update_deno_thread(self, deno=None):
        """Non-blocking atomic Deno updater with pinned tag & SHA-256 checksum verification."""
        if deno is None:
            if self._closing:
                return
            deno = find_deno()
            if not deno:
                installed = ensure_deno(
                    status_cb=lambda m: self._ui_call(lambda msg=m: self._set_bg_status(msg)),
                    is_cancelled=lambda: self._closing,
                )
                if installed and not self._closing:
                    ts = int(time.time())
                    self._ui_call(lambda t=ts: (
                        self._mark_deno_updated(t, notify=False),
                        self._set_bg_status("✓ Deno ready"),
                    ))
                return

        if not _is_self_updatable_deno(deno):
            ts = int(time.time())
            self._ui_call(lambda t=ts: self._mark_deno_updated(t, notify=False))
            return

        if not _DENO_DL_LOCK.acquire(blocking=False):
            return

        exe_tmp = None
        try:
            if self._closing:
                return
            installed_at = get_deno_installed_at()
            if installed_at and (time.time() - installed_at < UPDATE_INTERVAL):
                ts = int(installed_at)
                self._ui_call(lambda t=ts: self._mark_deno_updated(t, notify=False))
                return

            env = _clean_system_env((deno,), for_tool=deno)
            env["NO_COLOR"] = "1"
            cur_ver = None
            try:
                r_ver = _run_capture([deno, "--version"], timeout=15, env=env)
                if r_ver.returncode == 0:
                    m_cur = re.search(r"\bdeno\s+(\d+\.\d+\.\d+)", r_ver.stdout or "", re.IGNORECASE)
                    if m_cur:
                        cur_ver = m_cur.group(1)
            except Exception:
                return

            latest_ver = _fetch_deno_latest_version()
            if not latest_ver:
                return

            if cur_ver and tuple(int(p) for p in cur_ver.split(".")) >= tuple(int(p) for p in latest_ver.split(".")):
                ts = int(time.time())
                self._ui_call(lambda t=ts: self._mark_deno_updated(t, notify=False))
                return

            url = _deno_download_url(version=latest_ver)
            if not url or self._closing:
                return
            expected_sha256 = _fetch_deno_sha256(version=latest_ver)
            if not expected_sha256:
                _LOG.warning(
                    "Deno auto-update aborted (fail-closed): official SHA-256 checksum unavailable for %s",
                    latest_ver,
                )
                return

            exe_name = "deno.exe" if IS_WINDOWS else "deno"
            deno_dir = os.path.dirname(os.path.abspath(deno))

            exe_tmp = _download_and_stage_deno(
                url,
                deno_dir,
                exe_name,
                prefix=".deno_upd_",
                is_cancelled=lambda: self._closing,
                expected_sha256=expected_sha256,
            )
            if not exe_tmp:
                return

            if not try_begin_deno_update(is_closing=lambda: self._closing):
                if not self._closing:
                    _LOG.info("Deno atomic update deferred (yt-dlp/updater busy)")
                return

            try:
                _safe_replace(exe_tmp, deno)
                _unregister_temp(exe_tmp)
                exe_tmp = None
                try:
                    st = os.stat(deno)
                    with _DENO_VERIFY_LOCK:
                        _DENO_OK_CACHE[(os.path.abspath(deno), st.st_mtime_ns, st.st_size)] = True
                except OSError:
                    pass
                ts = int(time.time())
                _LOG.info(
                    "Deno atomically updated to %s (%s, sha256=%s)",
                    latest_ver, deno, "verified" if expected_sha256 else "unavailable",
                )
                self._ui_call(lambda t=ts: self._mark_deno_updated(t, notify=True))
            finally:
                end_deno_update()
        except Exception as exc:
            _LOG.warning("Deno auto-update failed: %s", exc)
        finally:
            if exe_tmp:
                _unregister_temp(exe_tmp)
                try:
                    if os.path.exists(exe_tmp):
                        os.remove(exe_tmp)
                except OSError:
                    pass
            _DENO_DL_LOCK.release()


    # ── Search ───────────────────────────────────────────────────────────────

    def search(self, save_history=True):
        if not isinstance(save_history, bool):
            save_history = True
        q = self.query.get().strip()
        if not q:
            return

        self._close_active_popup()
        req_id = self._cancel_and_bump_req()

        if save_history and self._current_page:
            self._push_current_to_history()
            self.forward_history.clear()
            self.fwd_btn.set_state("disabled")

        self._current_page = {"type": "search", "query": q, "data": None}
        self._videos = []

        self._render_gen += 1
        for w in self.frame.winfo_children():
            w.destroy()
        self.canvas.yview_moveto(0)

        mode, _target = _parse_search_target(q)
        if mode == "video":
            self.status.config(text="🔗 Loading video…")
        elif mode == "playlist":
            self.status.config(text="🔗 Loading playlist…")
        else:
            self.status.config(text="Searching…")

        threading.Thread(target=self._search_thread, args=(q, req_id), daemon=True).start()

    def _search_thread(self, q, req_id):
        if req_id != self._req_id or self._closing:
            return
        ytdlp = find_ytdlp()
        if not ytdlp:
            self._ui_call(lambda: self._set_status_if_current(req_id, "yt-dlp missing"))
            return
        if req_id != self._req_id or self._closing:
            return

        mode, target = _parse_search_target(q)
        if mode == "video":
            deno = ensure_deno(
                status_cb=lambda m: self._ui_call(lambda msg=m: self._set_status_if_current(req_id, msg)),
                is_cancelled=lambda: (req_id != self._req_id or self._closing),
            )
            if req_id != self._req_id or self._closing:
                return
        else:
            deno = find_deno()
        ytdlp_env = _clean_system_env((ytdlp, deno), for_tool=ytdlp)

        if mode == "video":
            deno_args = _ytdlp_deno_args(ytdlp, deno)
            cmd = [ytdlp, "--no-colors", "--no-playlist", *deno_args, "--dump-json", "--no-warnings", "--", target]
            timeout = 45
        elif mode == "playlist":
            cmd = [
                ytdlp, "--no-colors", "--flat-playlist",
                "--playlist-end", str(self._results),
                "--dump-json", "--no-warnings", "--", target,
            ]
            timeout = 45
        else:
            cmd = [
                ytdlp, "--no-colors",
                "--flat-playlist", "--dump-json", "--no-warnings",
                "--", f"ytsearch{self._results}:{target}",
            ]
            timeout = 35

        try:
            with _YtdlpUse():
                if req_id != self._req_id or self._closing:
                    return
                r = _run_capture(cmd, timeout=timeout, env=ytdlp_env, proc_hook=self._make_search_proc_hook(req_id))
            videos = _extract_videos_from_json_lines(r.stdout)

            if not videos and r.returncode != 0:
                err_src = (r.stderr or "").strip() or (r.stdout or "").strip()
                err = _strip_ansi(err_src.splitlines()[-1]) if err_src else f"yt-dlp exited (code {r.returncode})"
                if mode != "search":
                    self._ui_call(lambda m=err: self._show_error_if_current(req_id, m))
                else:
                    self._ui_call(lambda m=err: self._set_status_if_current(req_id, f"✗ {m[:55]}"))
                return

            page_info = {"type": "search", "query": q, "data": videos}
            self._ui_call(lambda: self._show_if_current(req_id, videos, page_info))
        except subprocess.TimeoutExpired:
            self._ui_call(lambda: self._set_status_if_current(req_id, "⏱ Timeout"))
        except Exception as e:
            msg = _strip_ansi(str(e))
            self._ui_call(lambda: self._set_status_if_current(req_id, msg))

    def _show_error_if_current(self, req_id, err_msg):
        if req_id != self._req_id:
            return
        self._close_active_popup()
        self._videos = []
        self._render_gen += 1
        for w in self.frame.winfo_children():
            w.destroy()
        self.canvas.itemconfig(self._win_id, anchor="n", width=0)
        self.canvas.coords(self._win_id, self._canvas_w() // 2, 0)
        self.canvas.yview_moveto(0)
        tk.Label(
            self.frame, text="Could not load URL.",
            fg=CLR_DANGER, bg=BG_CANVAS, font=(self.ui_font, 12, "bold"),
        ).pack(pady=(72, 6))
        tk.Label(
            self.frame, text=err_msg[:160],
            fg=CLR_SUBTEXT, bg=BG_CANVAS, font=(self.ui_font, 9),
            wraplength=560, justify="center",
        ).pack(pady=(0, 40))
        self.status.config(text=f"✗ {err_msg[:55]}")

    # ── Results Grid ─────────────────────────────────────────────────────────

    def _show(self, videos, page_info=None):
        self._videos = videos
        if page_info is not None:
            self._current_page = page_info
        else:
            self._current_page = {
                "type": "search",
                "query": self.query.get(),
                "data": videos,
            }
        self.status.config(text="1 result" if len(videos) == 1 else f"{len(videos)} results")
        self._render_grid(videos, preserve_scroll=False)

    def _render_grid(self, videos, preserve_scroll=False):
        if self._closing:
            return
        self._close_active_popup()
        saved_y = self.canvas.yview()[0] if preserve_scroll else 0.0

        self._render_gen += 1
        gen = self._render_gen

        for w in self.frame.winfo_children():
            w.destroy()

        if not videos:
            self.canvas.itemconfig(self._win_id, anchor="n", width=0)
            self.canvas.coords(self._win_id, self._canvas_w() // 2, 0)
            self.canvas.yview_moveto(0)
            tk.Label(
                self.frame, text="No results found.",
                fg=CLR_SUBTEXT, bg=BG_CANVAS, font=(self.ui_font, 12),
            ).pack(pady=80)
            return

        tw, th, cols = self._thumb_size()
        self._last_tw   = tw
        self._last_cols = cols
        self._apply_frame_geometry()

        ph_raw = Image.new("RGBA", (tw, th), (24, 28, 38, 255))
        ph_img = GlassRenderer.process_thumbnail(ph_raw, tw, th, radius=9)
        placeholder = ImageTk.PhotoImage(ph_img)
        self._placeholder_ref = placeholder

        def _render_batch(start_idx=0):
            if self._closing or gen != self._render_gen:
                return
            end_idx = min(len(videos), start_idx + GRID_BATCH_SIZE)
            for idx in range(start_idx, end_idx):
                v = videos[idx]
                row, col = divmod(idx, cols)
                vid   = v.get("id") or ""
                v_url = _resolve_video_url(v)
                thumb = _resolve_thumb_url(v, v_url)

                card = GlassCard(self.frame, self, v, tw, th, placeholder)
                card.grid(row=row, column=col, padx=10, pady=10)

                if thumb and not self._closing:
                    try:
                        self._thumb_pool.submit(self._thumb, vid or thumb, thumb, card, tw, th, gen)
                    except RuntimeError:
                        return

            if end_idx < len(videos):
                self.after(1, lambda: _render_batch(end_idx))
            else:
                self.canvas.update_idletasks()
                self.canvas.configure(scrollregion=self.canvas.bbox("all"))
                self.canvas.yview_moveto(saved_y if preserve_scroll else 0.0)

        _render_batch(0)
        self.canvas.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        if not preserve_scroll or len(videos) <= GRID_BATCH_SIZE:
            self.canvas.yview_moveto(saved_y if preserve_scroll else 0.0)

    # ── Thumbnails (ThreadPool + Thread-Local HTTP + LRU Cache) ─────────────

    def _thumb(self, vid, url, card, tw=216, th=122, gen=0):
        if self._closing or gen != self._render_gen:
            return
        try:
            raw_img = None
            cache_key = vid or url
            with self._thumb_cache_lock:
                if cache_key in self._thumb_cache:
                    self._thumb_cache.move_to_end(cache_key)
                    raw_img = self._thumb_cache[cache_key]

            if raw_img is None:
                sess = self._get_http_session()
                max_bytes = 5 * 1024 * 1024
                with sess.get(url, timeout=(5, 10), stream=True) as r:
                    if r.status_code != 200 or gen != self._render_gen:
                        return
                    cl = r.headers.get("Content-Length")
                    if cl and cl.isdigit() and int(cl) > max_bytes:
                        return
                    buf = bytearray()
                    for chunk in r.iter_content(chunk_size=32768):
                        if self._closing or gen != self._render_gen:
                            return
                        if chunk:
                            buf.extend(chunk)
                            if len(buf) > max_bytes:
                                return
                with Image.open(BytesIO(buf)) as im:
                    if (im.width * im.height) > MAX_THUMB_PX:
                        return
                    raw_img = im.convert("RGB")
                    raw_img.thumbnail((640, 360), LANCZOS_FILTER)
                with self._thumb_cache_lock:
                    self._thumb_cache[cache_key] = raw_img
                    self._thumb_cache.move_to_end(cache_key)
                    if len(self._thumb_cache) > THUMB_CACHE_MAX:
                        self._thumb_cache.popitem(last=False)

            if self._closing or gen != self._render_gen:
                return

            processed = GlassRenderer.process_thumbnail(raw_img, tw, th, radius=9)
            self._ui_call(lambda c=card, im=processed, g=gen: self._set_thumb(c, im, g))
        except Exception as exc:
            _LOG.debug("Thumbnail load failed (%s): %s", url, exc)

    def _set_thumb(self, card, pil_img, gen):
        if self._closing or gen != self._render_gen:
            return
        try:
            if not card.winfo_exists():
                return
            photo = ImageTk.PhotoImage(pil_img)
            card.set_thumbnail(photo)
        except Exception:
            pass

    # ── Playback (True Best / 4K / Updated yt-dlp / No-Playlist) ─────────────

    def _show_play_quality_popup(self, url, anchor=None):
        self._close_active_popup()
        popup, body = _make_glass_popup_shell(self)

        tk.Label(
            body,
            text="▶  Playback quality",
            bg=CLR_POPUP_HEAD, fg=CLR_SUBTEXT,
            font=(self.ui_font, 8, "bold"),
            padx=12, pady=7, anchor="w",
        ).pack(fill="x")
        tk.Frame(body, height=1, bg="#263042").pack(fill="x")

        PLAY_OPTIONS = [
            ("⭐  Best available", None),
            ("🎬  2160p 4K",           2160),
            ("🎬  1440p 2K",           1440),
            ("🎬  1080p Full HD",      1080),
            ("📺   720p HD",            720),
            ("📺   480p",               480),
            ("🔹   360p",               360),
            ("🔹   240p",               240),
            ("🔸   144p",               144),
        ]

        def _on_click_outside(e):
            if not popup.winfo_exists():
                self._unregister_popup(_on_click_outside)
                return
            wx, wy = popup.winfo_rootx(), popup.winfo_rooty()
            if wx <= e.x_root <= wx + popup.winfo_width() and wy <= e.y_root <= wy + popup.winfo_height():
                return
            _destroy()

        def _destroy(_e=None):
            self._unregister_popup(_on_click_outside)
            if popup.winfo_exists():
                popup.destroy()

        def _choose(quality):
            _destroy()
            self._play_quality = quality
            self._save_prefs()
            self._play(url, quality=quality)

        for text, qual in PLAY_OPTIONS:
            is_active = (qual == self._play_quality)
            mark = "✓ " if is_active else "   "
            fg   = CLR_GOLD if is_active else CLR_ACCENT
            lbl = tk.Label(
                body, text=f"{mark}{text}",
                bg=CLR_POPUP_BG, fg=fg,
                font=(self.ui_font, 9, "bold"),
                padx=12, pady=6, cursor="hand2", anchor="w", width=25,
            )
            lbl.pack(fill="x")
            lbl.bind("<Button-1>", lambda e, q=qual: _choose(q))
            lbl.bind("<Enter>", lambda e, lb=lbl: lb.config(bg=CLR_POPUP_HOVER))
            lbl.bind("<Leave>", lambda e, lb=lbl: lb.config(bg=CLR_POPUP_BG))

        popup.bind("<Escape>", _destroy)
        popup.update_idletasks()
        pw, ph = popup.winfo_reqwidth(), popup.winfo_reqheight()
        if anchor and anchor.winfo_exists():
            ax = anchor.winfo_rootx() + anchor.winfo_width() // 2
            ay = anchor.winfo_rooty() + 8
            px = ax - pw // 2
            py = ay - ph - 6
            if py < self.winfo_rooty():
                py = anchor.winfo_rooty() + 28
            ref_w = anchor
        else:
            ptr_x, ptr_y = _safe_pointer_xy(self)
            if ptr_x is None:
                ptr_x = self.winfo_rootx() + self.winfo_width() // 2
                ptr_y = self.winfo_rooty() + self.winfo_height() // 2
            px = ptr_x - pw // 2
            py = ptr_y - ph - 8
            ref_w = self

        px, py = _clamp_popup_xy(ref_w, px, py, pw, ph)
        _present_glass_popup(popup, px, py)

        open_serial = self._last_click_serial
        self.after_idle(
            lambda: popup.winfo_exists() and self._register_popup(_on_click_outside, _destroy, ignore_serial=open_serial)
        )

    def _play(self, url, quality=None):
        if not self.mpv:
            self.mpv = find_mpv()
        if not self.mpv:
            self._warn_mpv()
            return
        ytdlp = find_ytdlp()
        if not ytdlp:
            messagebox.showwarning("yt-dlp missing", "yt-dlp was not found.")
            return
        play_seq = getattr(self, "_play_seq", 0) + 1
        self._play_seq = play_seq
        threading.Thread(
            target=self._play_thread,
            args=(url, quality, ytdlp, play_seq),
            daemon=True,
        ).start()

    def _update_stop_btn_state(self):
        with self._dl_lock:
            active = sum(1 for e in self._active_downloads.values() if not e.get("cancelled"))
        try:
            self._stop_dl_btn.set_state("normal" if active > 0 else "disabled")
        except Exception:
            pass

    def _cancel_downloads(self, silent=False):
        procs_to_kill = []
        with self._dl_lock:
            self._dl_notice_until = 0.0
            self._dl_focus_id = None
            self._dl_focus_until = 0.0
            self._dl_status_seq += 1
            for entry in self._active_downloads.values():
                entry["cancelled"] = True
                if entry.get("proc") is not None:
                    procs_to_kill.append(entry["proc"])

        if procs_to_kill:
            def _kill_bg(procs):
                for p in procs:
                    _terminate_proc(p)
            threading.Thread(target=_kill_bg, args=(procs_to_kill,), daemon=True).start()

        if not silent:
            self._ui_call(self._update_stop_btn_state)
            self._ui_call(lambda: self.status.config(text="⏹ Download cancelled"))

    @staticmethod
    def _format_dl_badge(cnt, phase_text):
        """Formats the active download status badge with an [N] prefix when multiple downloads run."""
        text = (phase_text or "").strip()
        if cnt <= 1 or not text:
            return text
        for icon in ("⬇ ", "⚙ ", "🔍 ", "🌐 "):
            if text.startswith(icon):
                return f"{icon}[{cnt}] {text[len(icon):]}"
        return f"[{cnt}] {text}"

    def _update_dl_status(self, dl_id, phase_text, respect_notice=False):
        """Stores the current download phase and updates the badge without flicker across concurrent downloads."""
        now = time.monotonic()
        with self._dl_lock:
            entry = self._active_downloads.get(dl_id)
            if entry is None or entry.get("cancelled"):
                return
            entry["status"] = phase_text
            if respect_notice and now < self._dl_notice_until:
                return
            active_ids = [k for k, e in self._active_downloads.items() if not e.get("cancelled")]
            active_cnt = len(active_ids)
            if active_cnt > 1:
                if (
                    self._dl_focus_id in active_ids
                    and self._dl_focus_id != dl_id
                    and now < self._dl_focus_until
                ):
                    return
                if self._dl_focus_id != dl_id:
                    self._dl_focus_id = dl_id
                    self._dl_focus_until = now + 2.5
            else:
                self._dl_focus_id = dl_id
                self._dl_focus_until = 0.0
            self._dl_status_seq += 1
            seq = self._dl_status_seq
        msg = self._format_dl_badge(active_cnt, phase_text)
        def _apply_status(m=msg, s=seq):
            with self._dl_lock:
                if self._dl_status_seq != s:
                    return
            self.status.config(text=m)
        self._ui_call(_apply_status)

    def _restore_active_dl_status(self, expected_seq):
        """Restores the remaining active download status after a brief completion/error notice."""
        if self._closing:
            return
        with self._dl_lock:
            if self._dl_status_seq != expected_seq:
                return
            remaining = [e for e in self._active_downloads.values() if not e.get("cancelled")]
            if not remaining:
                return
            cnt = len(remaining)
            sample = remaining[-1].get("status") or f"⬇ {remaining[-1].get('label', 'Download')}…"
            self._dl_notice_until = 0.0
        msg = self._format_dl_badge(cnt, sample)
        self.status.config(text=msg)

    def _is_dl_cancelled(self, dl_id):
        with self._dl_lock:
            entry = self._active_downloads.get(dl_id)
            return True if (entry is None or entry.get("cancelled")) else False

    def _set_dl_proc(self, dl_id, proc):
        kill_now = False
        with self._dl_lock:
            entry = self._active_downloads.get(dl_id)
            if entry is None or entry.get("cancelled"):
                if proc is not None:
                    kill_now = True
            else:
                entry["proc"] = proc
        if kill_now:
            _terminate_proc(proc)

    def _download(self, url, title, fmt="mp4", quality=None, subtitle=None, is_live=False):
        self._close_hover_tooltip()
        if is_live:
            ok_live = messagebox.askyesno(
                "Live Stream",
                "This video appears to be an active live stream.\n"
                "Downloading a live stream may continue indefinitely "
                "until you click ✕ Stop.\n\nDo you want to continue?",
            )
            if not ok_live:
                return
        ytdlp = find_ytdlp()
        if not ytdlp:
            messagebox.showwarning("yt-dlp missing", "yt-dlp was not found.")
            return

        ffmpeg = find_ffmpeg()
        if fmt == "mp3" and not ffmpeg:
            messagebox.showwarning(
                "ffmpeg missing",
                "ffmpeg is required to convert to MP3.\n"
                "Place ffmpeg in the 'bin' folder or add it to PATH.",
            )
            return

        dl_dir = self._download_dir or self._default_download_dir()
        try:
            os.makedirs(dl_dir, exist_ok=True)
        except Exception as e:
            messagebox.showerror("Folder Error", f"Could not create folder:\n{dl_dir}\n\n{e}")
            return

        dl_key = (url.strip(), fmt, quality)
        quality_label = f" {quality}{'p' if fmt == 'mp4' else 'kbps'}" if quality else ""
        dl_label      = f"{fmt.upper()}{quality_label}"
        init_phase    = f"⬇ {dl_label}: {title[:28]}…"

        already_running = False
        notice_seq = None
        with self._dl_lock:
            for e in self._active_downloads.values():
                if not e.get("cancelled") and e.get("dl_key") == dl_key:
                    already_running = True
                    self._dl_status_seq += 1
                    notice_seq = self._dl_status_seq
                    self._dl_notice_until = time.monotonic() + 2.2
                    break
            if not already_running:
                self._dl_seq += 1
                dl_id = self._dl_seq
                self._active_downloads[dl_id] = {
                    "proc": None,
                    "cancelled": False,
                    "dl_key": dl_key,
                    "title": title,
                    "fmt": fmt,
                    "label": dl_label,
                    "status": init_phase,
                }
                active_cnt = sum(1 for e in self._active_downloads.values() if not e.get("cancelled"))
                self._dl_notice_until = 0.0
                self._dl_focus_id = dl_id
                self._dl_focus_until = time.monotonic() + 2.5
                self._dl_status_seq += 1

        if already_running:
            self.status.config(text=f"⚠ Already running ({dl_label})")
            self.after(2400, lambda s=notice_seq: self._restore_active_dl_status(s))
            return

        self._update_stop_btn_state()
        self.status.config(text=self._format_dl_badge(active_cnt, init_phase))

        threading.Thread(
            target=self._download_thread,
            args=(dl_id, ytdlp, ffmpeg, url, title, dl_dir, fmt, quality, subtitle),
            daemon=True,
        ).start()


# ══════════════════════════════════════════════════════════════════════════════
# Entry Point
# ══════════════════════════════════════════════════════════════════════════════

def main() -> None:
    """Launches the JKT FreePlayer GUI."""
    app = App()
    app._exit_on_close = True
    sig_stop = {"triggered": False}

    def _handle_signal(_signum, _frame):
        sig_stop["triggered"] = True

    try:
        signal.signal(signal.SIGINT, _handle_signal)
        if hasattr(signal, "SIGTERM"):
            signal.signal(signal.SIGTERM, _handle_signal)

        def _sig_poll():
            if sig_stop["triggered"] and not app._closing:
                app._sig_closed = True
                app._on_close()
                return
            if not app._closing:
                app.after(250, _sig_poll)

        app.after(250, _sig_poll)
    except Exception:
        pass

    try:
        app.mainloop()
    except KeyboardInterrupt:
        app._sig_closed = True
        app._on_close()


if __name__ == "__main__":
    main()
