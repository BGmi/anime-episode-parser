import contextlib
import re
from dataclasses import dataclass
from typing import Callable, List, Optional, Tuple, Union

from anime_episode_parser.cn import chinese_to_arabic

__all__ = [
    "EpisodeInfo",
    "is_batch_title",
    "parse_episode",
    "parse_episode_info",
]


@dataclass(frozen=True)
class EpisodeInfo:
    start: Optional[int]
    count: Optional[int]
    is_batch: bool = False


# --- Noise sanitization patterns ---
_FILE_EXT_PATTERN = re.compile(
    r"\.(?:mkv|mp4|avi|webm|flv|rmvb|mov|ts|ass|srt|ssa|vtt)$",
    re.IGNORECASE,
)
_DATE_PATTERN = re.compile(r"\b(?:19|20)\d{2}[-./]\d{1,2}[-./]\d{1,2}\b")
_YEAR_RANGE_PATTERN = re.compile(r"\b(?:19|20)\d{2}\s*[-~～]\s*(?:19|20)\d{2}\b")
_BRACKETED_YEAR_PATTERN = re.compile(r"[\[【(（]\s*(?:19|20)\d{2}\s*[\]】)）]")
_YEAR_ZH_PATTERN = re.compile(r"(?:19|20)\d{2}年版?")
_CRC32_PATTERN = re.compile(r"[\[【(（][0-9A-Fa-f]{8}[\]】)）]")
_RESOLUTION_WH_PATTERN = re.compile(r"\b\d{3,4}[xX×]\d{3,4}\b")
_RESOLUTION_P_PATTERN = re.compile(r"\b(?:2160|1080|720|576|480)[piPI]\b")
_TECH_TAG_PATTERN = re.compile(
    r"(?<![A-Za-z0-9])"
    r"(?:[xXhH]\.?26[45]|(?:8|10)-?bit|"
    r"(?:AAC|DDP|DD|AC3|DTS|EAC3|FLAC)\s*\d\.\d|"
    r"Hi10P|MA10P|Hi444PP|\d{2,3}fps|AV1)"
    r"(?![A-Za-z0-9])",
    re.IGNORECASE,
)
_AUDIO_CHANNEL_PATTERN = re.compile(r"(?<!\d)(?:2\.0|5\.1|7\.1)(?!\d)")

_NOISE_PATTERNS = (
    _DATE_PATTERN,
    _YEAR_RANGE_PATTERN,
    _BRACKETED_YEAR_PATTERN,
    _YEAR_ZH_PATTERN,
    _CRC32_PATTERN,
    _RESOLUTION_WH_PATTERN,
    _RESOLUTION_P_PATTERN,
    _TECH_TAG_PATTERN,
    _AUDIO_CHANNEL_PATTERN,
)

# --- Batch / Range patterns ---
_EPISODE_RANGE_ALL_ZH_NUM = re.compile(r"全\s*(\d{1,4})\s*[話话集]")
_EPISODE_RANGE_ALL_ZH_CN = re.compile(
    r"全\s*([一二三四五六七八九十百千万零〇两兩]+)\s*[話话集]"
)
_EPISODE_RANGE_SEASON = re.compile(
    r"\bS\d{1,2}E(\d{1,4})\s*[-~～]\s*E?(\d{1,4})\b",
    re.IGNORECASE,
)
_EPISODE_RANGE_EP = re.compile(
    r"(?<![A-Za-z])E[Pp]?(\d{1,4})\s*[-~～]\s*(?:E[Pp]?)?(\d{1,4})(?![A-Za-z0-9])",
    re.IGNORECASE,
)
_EPISODE_RANGE_ZH = re.compile(r"第?\s*(\d{1,4})\s*[-~～]\s*(\d{1,4})\s*[話话集]")
_EPISODE_RANGE_BRACKETS = re.compile(
    r"[\[【]\s*E?(\d{1,4})\s*[-~～]\s*E?(\d{1,4})\s*(?:(?:Fin|END|完|全|SP|OVA|OAD|\+[^\]】]*)?)\s*[\]】]",
    re.IGNORECASE,
)
_EPISODE_RANGE_SUFFIX = re.compile(
    r"(?<!\d)(\d{1,4})\s*[-~～]\s*(\d{1,4})\s*(?:Fin\b|END\b|完)",
    re.IGNORECASE,
)
_EPISODE_RANGE_GENERAL = re.compile(
    r"(?<![A-Za-z0-9.])(\d{2,4})\s*[-~～]\s*(\d{2,4})(?![A-Za-z0-9.])"
)

# --- Single episode patterns ---
_EPISODE_ZH = re.compile(r"第?\s?(\d{1,4})\s?[話话集]")
_EPISODE_ALL_ZH = re.compile(r"第([^第]*?)[話话集]")
_EPISODE_WITH_VERSION = re.compile(
    r"[\[【\s-]\s*E?[Pp]?(\d{1,4})\s*v\d+(?:\s*(?:END|Fin))?(?:[\]】\s]|$)",
    re.IGNORECASE,
)
_EPISODE_WITH_BRACKETS = re.compile(
    r"[【\[]\s*E?(\d{1,4})\s*(?:END|Fin)?\s*[】\]]",
    re.IGNORECASE,
)
_EPISODE_WITH_EP = re.compile(r"(?<![A-Za-z])EP(\d{1,4})(?![A-Za-z0-9])", re.IGNORECASE)
_EPISODE_WITH_SEASON = re.compile(r"\bS\d{1,2}E(\d{1,4})(?:v\d+)?\b", re.IGNORECASE)
_EPISODE_WITH_SEASON_WORDS = re.compile(
    r"\bSeason\s+\d{1,2}\s+Episode\s+(\d{1,4})\b",
    re.IGNORECASE,
)
_EPISODE_WITH_SEASON_X = re.compile(r"\b\d{1,2}x(\d{1,4})\b", re.IGNORECASE)
_EPISODE_WITH_STAR = re.compile(r"[★☆](?:第\s*)?0*([1-9]\d{0,2})(?=[\s(（)）\]】★☆_.])")
_EPISODE_WITH_DASH = re.compile(
    r"(?:^|\s)-\s*0*([1-9]\d{0,3})(?:v\d+)?(?=\s*(?:[\[【(（]|$|\s))"
)
_EPISODE_ONLY_NUM = re.compile(r"^([\d]{2,4})$")
_EPISODE_OVA_OAD = re.compile(r"([\d]{2,})\s?\((?:OVA|OAD)\)]")

_FALLBACK_PATTERNS = (
    _EPISODE_ZH,
    _EPISODE_ALL_ZH,
    _EPISODE_WITH_BRACKETS,
    _EPISODE_ONLY_NUM,
    _EPISODE_WITH_EP,
    _EPISODE_OVA_OAD,
    _EPISODE_WITH_VERSION,
    _EPISODE_WITH_SEASON,
    _EPISODE_WITH_SEASON_WORDS,
    _EPISODE_WITH_SEASON_X,
)

# --- Pure season-pack / batch indicator patterns ---
_EXTRA_INDICATOR_PATTERN = re.compile(
    r"(?<![A-Za-z0-9])(?:NCOP|NCED|PV|CM|MENU|BDMENU|PREVIEW|TRAILER|TEASER|SCAN|SCANS|FONTS?)\d*(?![A-Za-z0-9])",
    re.IGNORECASE,
)
_BATCH_KEYWORD_PATTERN = re.compile(
    r"(?:合集|全集|完整版|(?<![A-Za-z])(?:Complete|Batch|BD-?BOX|BD\s+BOX)(?![A-Za-z]))",
    re.IGNORECASE,
)
_PURE_SEASON_PACK_PATTERN = re.compile(
    r"(?:[\[【(（.]\s*S\d{1,2}\s*[\]】)）.]|\bSeason\s*\d{1,2}\b)",
    re.IGNORECASE,
)


def _sanitize_title(title: str) -> str:
    cleaned = _FILE_EXT_PATTERN.sub("", title.strip())
    for pattern in _NOISE_PATTERNS:
        cleaned = pattern.sub(" ", cleaned)
    return cleaned


def get_real_episode(episode_list: Union[List[str], List[int]]) -> int:
    return min(int(x) for x in episode_list)


def episode_range(
    e: List[Tuple[str, str]],
    convert: Callable[[str], int] = int,
) -> Tuple[int, int]:
    first = e[0]
    start = convert(first[0])
    end = convert(first[1])
    return start, end - start + 1


def _match_range(cleaned: str) -> Optional[Tuple[int, int]]:
    m = _EPISODE_RANGE_ALL_ZH_NUM.search(cleaned)
    if m:
        count = int(m.group(1))
        if count > 0:
            return 1, count

    m = _EPISODE_RANGE_ALL_ZH_CN.search(cleaned)
    if m:
        with contextlib.suppress(Exception):
            count = chinese_to_arabic(m.group(1))
            if count > 0:
                return 1, count

    for pattern in (
        _EPISODE_RANGE_SEASON,
        _EPISODE_RANGE_EP,
        _EPISODE_RANGE_ZH,
        _EPISODE_RANGE_BRACKETS,
        _EPISODE_RANGE_SUFFIX,
        _EPISODE_RANGE_GENERAL,
    ):
        matches = pattern.findall(cleaned)
        for start_str, end_str in matches:
            start, end = int(start_str), int(end_str)
            if 0 < start < end:
                return start, end - start + 1

    return None


def _is_pure_batch_title(cleaned: str) -> bool:
    if _EXTRA_INDICATOR_PATTERN.search(cleaned):
        return False
    return bool(
        _BATCH_KEYWORD_PATTERN.search(cleaned)
        or _PURE_SEASON_PACK_PATTERN.search(cleaned)
    )


def parse_episode_info(episode_title: str) -> EpisodeInfo:
    """Parse episode start, count, and batch flag from a title or filename."""
    cleaned = _sanitize_title(episode_title)

    # 1. Explicit ranges / batch counts first
    ranged = _match_range(cleaned)
    if ranged is not None:
        start, count = ranged
        return EpisodeInfo(start=start, count=count, is_batch=count > 1)

    # 2. Explicit single-episode patterns
    m_zh = _EPISODE_ZH.findall(cleaned)
    if m_zh and m_zh[0].isdigit():
        return EpisodeInfo(start=int(m_zh[0]), count=1, is_batch=False)

    m_all_zh = _EPISODE_ALL_ZH.findall(cleaned)
    if m_all_zh and m_all_zh[0]:
        with contextlib.suppress(Exception):
            e = chinese_to_arabic(m_all_zh[0])
            return EpisodeInfo(start=e, count=1, is_batch=False)

    m_ver = _EPISODE_WITH_VERSION.findall(cleaned)
    if m_ver and m_ver[0].isdigit():
        return EpisodeInfo(start=int(m_ver[0]), count=1, is_batch=False)

    for regexp in (
        _EPISODE_WITH_SEASON,
        _EPISODE_WITH_SEASON_WORDS,
        _EPISODE_WITH_SEASON_X,
    ):
        matches = regexp.findall(cleaned)
        if matches:
            return EpisodeInfo(start=get_real_episode(matches), count=1, is_batch=False)

    m_brackets = _EPISODE_WITH_BRACKETS.findall(cleaned)
    if m_brackets:
        return EpisodeInfo(start=get_real_episode(m_brackets), count=1, is_batch=False)

    m_ep = _EPISODE_WITH_EP.findall(cleaned)
    if m_ep:
        return EpisodeInfo(start=get_real_episode(m_ep), count=1, is_batch=False)

    m_star = _EPISODE_WITH_STAR.findall(cleaned)
    if m_star:
        return EpisodeInfo(start=get_real_episode(m_star), count=1, is_batch=False)

    m_dash = _EPISODE_WITH_DASH.findall(cleaned)
    if m_dash:
        return EpisodeInfo(start=int(m_dash[-1]), count=1, is_batch=False)

    # 3. Token-level fallback
    spare: Optional[int] = None
    rest: List[int] = []
    for token in (
        cleaned.replace("★", " ")
        .replace("[", " ")
        .replace("【", ",")
        .replace("_", " ")
        .split(" ")
    ):
        for regexp in _FALLBACK_PATTERNS:
            match = regexp.findall(token)
            if match:
                m_val: Optional[int] = None
                if isinstance(match[0], tuple) and match[0][0].isdigit():
                    m_val = int(match[0][0])
                elif isinstance(match[0], str) and match[0].isdigit():
                    m_val = int(match[0])

                if m_val is not None:
                    if m_val > 1000:
                        spare = m_val
                    else:
                        rest.append(m_val)

    if rest:
        return EpisodeInfo(start=get_real_episode(rest), count=1, is_batch=False)

    if spare:
        return EpisodeInfo(start=spare, count=1, is_batch=False)

    # 4. Distinguish pure season-pack / batch titles from unparseable titles
    return EpisodeInfo(start=None, count=None, is_batch=_is_pure_batch_title(cleaned))


def parse_episode(episode_title: str) -> Tuple[Optional[int], Optional[int]]:
    """
    parse episode from title
    :param episode_title: episode title
    :type episode_title: str
    :return: episode of start, episode count
    """
    info = parse_episode_info(episode_title)
    return info.start, info.count


def is_batch_title(episode_title: str) -> bool:
    """Return True if the title represents a multi-episode batch or season pack."""
    return parse_episode_info(episode_title).is_batch
