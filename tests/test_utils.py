from typing import List, Tuple, Optional

import pytest

from anime_episode_parser import (
    EpisodeInfo,
    is_batch_title,
    parse_episode,
    parse_episode_info,
)

_episode_cases: List[Tuple[str, Tuple[Optional[int], Optional[int]]]] = [
    (
        "[YMDR][哥布林殺手][Goblin Slayer][2018][01][1080p][AVC][JAP][BIG5][MP4-AAC][繁中]",
        (1, 1),
    ),
    (
        "【安達與島村】【第二話】【1080P】【繁體中文】【AVC】",
        (2, 1),
    ),
    (
        "のんのんびより のんすとっぷ 第02话 BIG5 720p MP4",
        (2, 1),
    ),
    (
        "OVA 噬血狂袭 Strike the Blood IV [E01][720P][GB][BDrip]",
        (1, 1),
    ),
    (
        "Kumo Desu ga, Nanika - 01 v2 [1080p][繁体]",
        (1, 1),
    ),
    (
        "Re Zero Isekai Seikatsu S02 - 17 [Baha][1080p][AVC AAC]",
        (17, 1),
    ),
    # range
    (
        "【安達與島村】【第01-02話】【1080P】【繁體中文】【AVC】",
        (1, 2),
    ),
    (
        "[从零开始的异世界生活 第二季_Re Zero S2][34-35][繁体][720P][MP4]",
        (34, 2),
    ),
    (
        "Strike The Blood IV][OVA][05-06][1080P][GB][MP4]",
        (5, 2),
    ),
    (
        "[Legend of the Galactic Heroes 银河英雄传说][全110话+外传+剧场版][MKV][外挂繁中]",
        (1, 110),
    ),
    (
        "不知道什么片 全二十话",
        (1, 20),
    ),
    (
        "不知道什么片 全20话",
        (1, 20),
    ),
    (
        "[银色子弹字幕组][名侦探柯南][第1005集 36格的完美犯罪（后篇）][繁日双语MP4][1080P]",
        (1005, 1),
    ),
    (
        "[Lilith-Raws] 如果究极进化的完全沉浸 RPG 比现实还更像垃圾游戏的话 / Full Dive - 02 [Baha][WEB-DL][1080p][AVC AAC][CHT][MP4]",
        (2, 1),
    ),
    (
        "[Lilith-Raws] 86 - Eighty Six - 01 [Baha][WEB-DL][1080p][AVC AAC][CHT][MP4]",
        (1, 1),
    ),
    (
        "【幻樱字幕组】【青梅竹马绝对不会输的恋爱喜剧 Osamake】【01~12】【BIG5_MP4】【1280X720】【合集】",
        (1, 12),
    ),
    (
        "【喵萌奶茶屋】★04月新番★[Vivy -Fluorite Eye’s Song-][01-13END][720p][简体][招募翻译校对]",
        (1, 13),
    ),
    (
        "[DBD-Raws][龙珠Z 30周年纪念版/Dragonball Z 30th Anniversary Collection/ドラゴンボール Z][S3][75-107+特典映像][1080P][BDRip][HEVC-10bit][THD+AC3][MKV]",
        (75, 33),
    ),
    (
        "[银色子弹字幕组][名侦探柯南][第1068集 圆谷光彦的侦探笔记][简日双语MP4][1080P]",
        (1068, 1),
    ),
    (
        "[银色子弹字幕组][名侦探柯南][第1071集 工藤优作的推理秀（前篇）][简日双语MP4][1080P]",
        (1071, 1),
    ),
    (
        "[喵萌Production&LoliHouse] 偶像大师 灰姑娘女孩 U149 / THE IDOLM@STER CINDERELLA GIRLS U149 - 03 [WebRip 1080p HEVC-10bit AAC][简繁日内封字幕]",
        (3, 1),
    ),
    (
        "[喵萌Production&LoliHouse] 偶像大师 灰姑娘女孩 U149 / THE IDOLM@STER CINDERELLA GIRLS U149 - 04v2 [WebRip 1080p HEVC-10bit AAC][简繁日内封字幕]",
        (4, 1),
    ),
    (
        "[星火字幕组][填坑][2017-03-18&2017-3-24][名侦探柯南][853-854][樱花班的回忆][生肉无字幕[1080P][MP4]",
        (853, 2),
    ),
    (
        "乡下大叔成为剑圣 / 乡下大叔成为剑圣 - EP02 [简 / 繁] (1080p AMZN WEB-DL H.264 AAC2.0+DDP2.0 SRTx2)",
        (2, 1),
    ),
    (
        "六四位元字幕组★重启人生的千金小姐正在攻略龙帝陛下 Yarinaoshi Reijou wa Ryuutei Heika o Kouryakuchuu★11★1920x1080★AVC AAC MP4★繁体中文",
        (11, 1),
    ),
    (
        "乱马1/2「らんま1/2」Ranma1/2 2024年版 第2期 S02E09 1080p 日英双语-多国字幕",
        (9, 1),
    ),
    (
        "I Became a Legend after My 10 Year Long Last Stand S01E2 1080p",
        (2, 1),
    ),
    (
        "I Became a Legend after My 10 Year Long Last Stand S01E01 1080p",
        (1, 1),
    ),
    (
        "I Became a Legend after My 10 Year Long Last Stand S01E12 1080p",
        (12, 1),
    ),
    (
        "I Became a Legend after My 10 Year Long Last Stand s1e1 1080p",
        (1, 1),
    ),
    (
        "I Became a Legend after My 10 Year Long Last Stand Season 1 Episode 12 1080p",
        (12, 1),
    ),
    (
        "I Became a Legend after My 10 Year Long Last Stand 1x12 1080p",
        (12, 1),
    ),
    (
        "THE.GHOST.IN.THE.SHELL.S01E01.EPISODE.01.PROLOGUE.SUPER.SPARTAN.i.1080p.AMZN.WEB-DL.DUAL.DDP2.0.H.264-VARYG.mkv",
        (1, 1),
    ),
    (
        "I.Became.a.Legend.after.My.10.Year.Long.Last.Stand.S01E02.There.Was.a.Formidable.Foe.Deep.inside.the.Den.1080p.CR.WEB-DL.AAC2.0.H.264-VARYG.mkv",
        (2, 1),
    ),
    (
        "THE.GHOST.IN.THE.SHELL.S1E1.EPISODE.01.PROLOGUE.1080p.mkv",
        (1, 1),
    ),
    (
        "the.ghost.in.the.shell.s01e01.episode.01.prologue.1080p.mkv",
        (1, 1),
    ),
    (
        "the.ghost.in.the.shell.s01e1.episode.01.prologue.1080p.mkv",
        (1, 1),
    ),
    (
        "the.ghost.in.the.shell.s1e10.episode.10.prologue.1080p.mkv",
        (10, 1),
    ),
    (
        "I.Became.a.Legend.after.My.10.Year.Long.Last.Stand.1x02.Title.1080p.mkv",
        (2, 1),
    ),
    # Batch formats (Mikan / BangumiMoe / DMHY real-world titles)
    (
        "[NEST] 愚者之夜 / Fool Night [01-12Fin][1080p][简繁日内封]",
        (1, 12),
    ),
    (
        "[SubGroup] 愚者之夜 S01E01~12 [1080p][WEB-DL]",
        (1, 12),
    ),
    (
        "[SubGroup] 愚者之夜 S01E01-E12 [1080p][NF WEB-DL]",
        (1, 12),
    ),
    (
        "[SubGroup] 愚者之夜 [01-12 END][1080p][HEVC-10bit]",
        (1, 12),
    ),
    (
        "[SubGroup] Fool Night EP01-12 [1080p][x265][AAC2.0]",
        (1, 12),
    ),
    (
        "[SubGroup] Fool Night 1-12完 [1080p]",
        (1, 12),
    ),
    (
        "[SubGroup] 愚者之夜 全12话 [1080p][简繁日]",
        (1, 12),
    ),
    (
        "[SubGroup] 愚者之夜 全12集 [1080p][简繁日]",
        (1, 12),
    ),
    (
        "[SubGroup] 愚者之夜 第01-12话 [1080p]",
        (1, 12),
    ),
    (
        "[7³ACG] 躲在超市后门抽烟的两人/Super no Ura de Yani Suu Futari S01 | 01-12 [简繁字幕] WEBRip 1080p AV1 AAC 2.0",
        (1, 12),
    ),
    # Star-separated episode
    (
        "六四位元字幕组★躲在超市后门抽烟的两人 Super no Ura de Yani Suu Futari★07(abema先行版)★1920x1080★AVC AAC MP4★繁体中文",
        (7, 1),
    ),
    # Single episode filenames inside batch torrents
    (
        "[NEST] Fool Night - 01 [1080p][HEVC-10bit][AAC2.0][A1B2C3D4].mkv",
        (1, 1),
    ),
    (
        "[NEST] Fool Night - 01v2 [1080p][x265][10bit].mkv",
        (1, 1),
    ),
    (
        "[NEST] Fool Night [03][1080p][12345678].mkv",
        (3, 1),
    ),
    (
        "【字幕组】愚者之夜【04】[1080P].mp4",
        (4, 1),
    ),
    (
        "Fool.Night.S01E05.1080p.NF.WEB-DL.DDP5.1.H.264-GROUP.mkv",
        (5, 1),
    ),
    (
        "Fool Night EP06 [1920x1080][x264][10bit].mkv",
        (6, 1),
    ),
    (
        "愚者之夜 第07话 [1080p].mkv",
        (7, 1),
    ),
    (
        "[SubGroup] Fool Night - 08.mkv",
        (8, 1),
    ),
    (
        "[SubGroup] Fool Night - 09v2.mkv",
        (9, 1),
    ),
    (
        "Fool_Night_01_1080p.mkv",
        (1, 1),
    ),
    (
        "01.mkv",
        (1, 1),
    ),
    (
        "[SubGroup] Anime - 1080p [A1B2C3D4].mkv",
        (None, None),
    ),
    # Anti-false-positive noise cases
    (
        "弱弱老师.Yowayowa.Sensei.S01..1080p.UNCENSORED.ADN.WEB-DL [2026]",
        (None, None),
    ),
    (
        "[SubGroup] Anime Title (2024-2025) [1080p][x265][10bit][AAC2.0][A1B2C3D4]",
        (None, None),
    ),
    (
        "[SubGroup] Anime Title [2024] [1920x1080] [x264] [5.1] [12345678]",
        (None, None),
    ),
]


@pytest.mark.parametrize(("title", "episode"), _episode_cases)
def test_episode_parse(
    title: str,
    episode: Tuple[Optional[int], Optional[int]],
) -> None:
    assert (
        parse_episode(title) == episode
    ), f"\ntitle: {title!r}\nepisode: {episode}\nparsed episode: {parse_episode(title)}"


_episode_info_cases: List[Tuple[str, EpisodeInfo]] = [
    (
        "[NEST] 愚者之夜 / Fool Night [01-12Fin][1080p][简繁日内封]",
        EpisodeInfo(start=1, count=12, is_batch=True),
    ),
    (
        "[SubGroup] 愚者之夜 S01E01~12 [1080p]",
        EpisodeInfo(start=1, count=12, is_batch=True),
    ),
    (
        "[SubGroup] 愚者之夜 [S01][1080p][WEB-DL]",
        EpisodeInfo(start=None, count=None, is_batch=True),
    ),
    (
        "弱弱老师.Yowayowa.Sensei.S01..1080p.UNCENSORED.ADN.WEB-DL [2026]",
        EpisodeInfo(start=None, count=None, is_batch=True),
    ),
    (
        "[SubGroup] Fool Night Complete [1080p][HEVC-10bit]",
        EpisodeInfo(start=None, count=None, is_batch=True),
    ),
    (
        "[SubGroup] 愚者之夜 全集 [1080p]",
        EpisodeInfo(start=None, count=None, is_batch=True),
    ),
    (
        "[SubGroup] Fool Night S01 PV [1080p]",
        EpisodeInfo(start=None, count=None, is_batch=False),
    ),
    (
        "[SubGroup] Anime Title (2024-2025) [1080p][x265][10bit][AAC2.0][A1B2C3D4]",
        EpisodeInfo(start=None, count=None, is_batch=False),
    ),
    (
        "[NEST] Fool Night - 01 [1080p].mkv",
        EpisodeInfo(start=1, count=1, is_batch=False),
    ),
]


@pytest.mark.parametrize(("title", "expected"), _episode_info_cases)
def test_parse_episode_info(title: str, expected: EpisodeInfo) -> None:
    assert parse_episode_info(title) == expected
    assert is_batch_title(title) is expected.is_batch
