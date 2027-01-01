"""Headless checks for playlist, metadata, M3U, and missing-file handling."""

from __future__ import annotations

import math
import struct
import sys
import tempfile
import unittest
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from mutagen.id3 import TALB, TIT2, TPE1
from mutagen.wave import WAVE

from app.metadata import extract_cover, format_duration, is_supported_audio, read_metadata
from app.playlist import PlaylistManager, RepeatMode, collect_audio_files


def write_wav(path: Path, seconds: float = 0.4, freq: float = 440.0) -> None:
    rate = 22050
    frames = int(rate * seconds)
    with wave.open(str(path), "w") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        samples = bytearray()
        for i in range(frames):
            value = int(12000 * math.sin(2 * math.pi * freq * i / rate))
            samples.extend(struct.pack("<h", value))
        handle.writeframes(bytes(samples))


def tag_wav(path: Path, title: str, artist: str, album: str) -> None:
    audio = WAVE(path)
    if audio.tags is None:
        audio.add_tags()
    audio.tags.add(TIT2(encoding=3, text=title))
    audio.tags.add(TPE1(encoding=3, text=artist))
    audio.tags.add(TALB(encoding=3, text=album))
    audio.save()


class MetadataTests(unittest.TestCase):
    def test_supported_extensions(self) -> None:
        self.assertTrue(is_supported_audio("song.MP3"))
        self.assertTrue(is_supported_audio("a.wav"))
        self.assertTrue(is_supported_audio("a.flac"))
        self.assertTrue(is_supported_audio("a.ogg"))
        self.assertFalse(is_supported_audio("notes.txt"))

    def test_format_duration(self) -> None:
        self.assertEqual(format_duration(65), "1:05")
        self.assertEqual(format_duration(3661), "1:01:01")

    def test_read_wav_tags_and_duration(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tagged.wav"
            write_wav(path, seconds=0.5)
            tag_wav(path, "Night Drive", "Ada", "City Lights")
            meta = read_metadata(path)
            self.assertEqual(meta.title, "Night Drive")
            self.assertEqual(meta.artist, "Ada")
            self.assertEqual(meta.album, "City Lights")
            self.assertGreater(meta.duration, 0.4)
            self.assertFalse(meta.missing)
            self.assertIsNone(meta.error)

    def test_missing_file_does_not_raise(self) -> None:
        meta = read_metadata("/tmp/definitely-missing-track-xyz.mp3")
        self.assertTrue(meta.missing)
        self.assertEqual(meta.error, "File not found")

    def test_corrupted_file_does_not_raise(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "broken.mp3"
            path.write_bytes(b"this is not audio")
            meta = read_metadata(path)
            self.assertFalse(meta.missing)
            self.assertTrue(meta.error or meta.title == "broken")
            self.assertIsNone(extract_cover(path))


class PlaylistTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name)
        nested = self.folder / "album" / "disc"
        nested.mkdir(parents=True)
        self.track_a = self.folder / "alpha.wav"
        self.track_b = nested / "beta.wav"
        write_wav(self.track_a)
        write_wav(self.track_b, freq=550)
        tag_wav(self.track_a, "Alpha", "Ann", "One")
        tag_wav(self.track_b, "Beta", "Bob", "Two")
        (self.folder / "readme.txt").write_text("ignore me", encoding="utf-8")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_recursive_folder_scan(self) -> None:
        found = collect_audio_files(self.folder)
        names = {Path(item).name for item in found}
        self.assertEqual(names, {"alpha.wav", "beta.wav"})

    def test_add_metadata_filter_and_remove(self) -> None:
        manager = PlaylistManager()
        manager.add_paths(collect_audio_files(self.folder), load_metadata=True)
        self.assertEqual(len(manager), 2)
        titles = {track.title for track in manager.tracks}
        self.assertEqual(titles, {"Alpha", "Beta"})
        bob_index = next(i for i, track in enumerate(manager.tracks) if track.artist == "Bob")
        self.assertEqual(manager.filtered_indices("bob"), [bob_index])
        manager.remove_indices([0])
        self.assertEqual(len(manager), 1)

    def test_shuffle_repeat_navigation(self) -> None:
        manager = PlaylistManager()
        extra = self.folder / "gamma.wav"
        write_wav(extra, freq=330)
        manager.add_paths([self.track_a, self.track_b, extra], load_metadata=False)
        manager.set_current(0)
        manager.set_repeat(RepeatMode.OFF)
        self.assertEqual(manager.next_index(), 1)
        manager.set_current(2)
        self.assertIsNone(manager.next_index())
        manager.set_repeat(RepeatMode.ALL)
        self.assertEqual(manager.next_index(), 0)
        manager.set_repeat(RepeatMode.ONE)
        manager.set_current(1)
        self.assertEqual(manager.next_index(autoplay=True), 1)
        self.assertEqual(manager.next_index(autoplay=False), 2)
        manager.set_repeat(RepeatMode.OFF)
        manager.set_shuffle(True)
        start = manager._order[0]
        manager.set_current(start)
        seen = {manager.current_index}
        for _ in range(2):
            nxt = manager.next_index()
            self.assertIsNotNone(nxt)
            manager.set_current(nxt)
            seen.add(nxt)
        self.assertEqual(seen, {0, 1, 2})
        self.assertIsNone(manager.next_index())

    def test_m3u_save_and_load_including_missing(self) -> None:
        manager = PlaylistManager()
        manager.add_paths([self.track_a, self.track_b], load_metadata=True)
        missing = self.folder / "gone.wav"
        manager.add_track(missing, load_metadata=True)
        playlist_path = self.folder / "list.m3u"
        manager.save_m3u(playlist_path)
        text = playlist_path.read_text(encoding="utf-8")
        self.assertIn("#EXTM3U", text)
        self.assertIn("gone.wav", text)

        loaded = PlaylistManager()
        count = loaded.load_m3u(playlist_path, load_metadata=True)
        self.assertEqual(count, 3)
        self.assertEqual(loaded.tracks[0].title, "Alpha")
        self.assertTrue(loaded.tracks[2].missing)
        self.assertEqual(loaded.tracks[2].error, "File not found")

    def test_relative_m3u_paths(self) -> None:
        playlist_path = self.folder / "relative.m3u"
        playlist_path.write_text("#EXTM3U\n#EXTINF:1,Ann - Alpha\nalpha.wav\n", encoding="utf-8")
        manager = PlaylistManager()
        manager.load_m3u(playlist_path, load_metadata=True)
        self.assertEqual(len(manager), 1)
        self.assertTrue(Path(manager.tracks[0].path).is_file())
        self.assertEqual(manager.tracks[0].title, "Alpha")


class ImportTests(unittest.TestCase):
    def test_ui_modules_import(self) -> None:
        from app.main_window import MainWindow
        from app.player import AudioPlayer
        from app.mini_player import MiniPlayer
        from app.tray import TrayController

        self.assertTrue(MainWindow)
        self.assertTrue(AudioPlayer)
        self.assertTrue(MiniPlayer)
        self.assertTrue(TrayController)


if __name__ == "__main__":
    unittest.main()
