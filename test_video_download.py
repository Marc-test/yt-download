"""Tests for video_download.py — exit codes, summary, and CLI surface.

All yt-dlp invocations are mocked so no network access is required.
"""

import sys
from unittest import mock

import pytest

import video_download


def _write_url_file(tmp_path, lines):
    url_file = tmp_path / "urls.txt"
    url_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return url_file


def _run_main(monkeypatch, argv):
    monkeypatch.setattr(sys, "argv", argv)
    video_download.main()


class TestDownloadReturnValue:
    def test_returns_true_on_success(self, tmp_path, monkeypatch):
        run = mock.Mock(returncode=0)
        monkeypatch.setattr(video_download.subprocess, "run", mock.Mock(return_value=run))
        assert video_download.download("https://youtu.be/ok", "mp4", tmp_path) is True

    def test_returns_false_on_failure(self, tmp_path, monkeypatch):
        run = mock.Mock(returncode=1)
        monkeypatch.setattr(video_download.subprocess, "run", mock.Mock(return_value=run))
        assert video_download.download("https://youtu.be/bad", "mp4", tmp_path) is False

    def test_returns_false_when_yt_dlp_missing(self, tmp_path, monkeypatch, capsys):
        monkeypatch.setattr(
            video_download.subprocess,
            "run",
            mock.Mock(side_effect=FileNotFoundError),
        )
        assert (
            video_download.download("https://youtu.be/gone", "mp4", tmp_path)
            is False
        )
        captured = capsys.readouterr()
        assert "✗ Failed:" in captured.err


class TestExitCodeAndSummary:
    def test_all_failures_exit_nonzero(self, tmp_path, monkeypatch, capsys):
        url_file = _write_url_file(
            tmp_path, ["https://youtu.be/a", "https://youtu.be/b"]
        )
        monkeypatch.setattr(
            video_download.subprocess,
            "run",
            mock.Mock(return_value=mock.Mock(returncode=1)),
        )
        with pytest.raises(SystemExit) as exc:
            _run_main(monkeypatch, ["video_download.py", str(url_file)])
        assert exc.value.code == 1
        captured = capsys.readouterr()
        assert "Completed: 0 ok, 2 failed" in captured.out
        assert captured.err.count("✗ Failed:") == 2

    def test_all_successes_exit_zero(self, tmp_path, monkeypatch, capsys):
        url_file = _write_url_file(
            tmp_path, ["https://youtu.be/a", "https://youtu.be/b"]
        )
        monkeypatch.setattr(
            video_download.subprocess,
            "run",
            mock.Mock(return_value=mock.Mock(returncode=0)),
        )
        _run_main(monkeypatch, ["video_download.py", str(url_file)])
        captured = capsys.readouterr()
        assert "Completed: 2 ok, 0 failed" in captured.out
        assert captured.err == ""

    def test_mixed_results_exit_nonzero(self, tmp_path, monkeypatch, capsys):
        url_file = _write_url_file(
            tmp_path, ["https://youtu.be/good", "https://youtu.be/bad"]
        )
        monkeypatch.setattr(
            video_download.subprocess,
            "run",
            mock.Mock(side_effect=[mock.Mock(returncode=0), mock.Mock(returncode=1)]),
        )
        with pytest.raises(SystemExit) as exc:
            _run_main(monkeypatch, ["video_download.py", str(url_file)])
        assert exc.value.code == 1
        captured = capsys.readouterr()
        assert "Completed: 1 ok, 1 failed" in captured.out

    def test_no_urls_exits_zero(self, tmp_path, monkeypatch, capsys):
        url_file = _write_url_file(tmp_path, ["# only a comment", "   "])
        run_mock = mock.Mock()
        monkeypatch.setattr(video_download.subprocess, "run", run_mock)
        with pytest.raises(SystemExit) as exc:
            _run_main(monkeypatch, ["video_download.py", str(url_file)])
        assert exc.value.code == 0
        captured = capsys.readouterr()
        assert "No URLs found in file." in captured.out
        run_mock.assert_not_called()

    def test_blank_and_comment_lines_filtered_by_main(self, tmp_path, monkeypatch, capsys):
        url_file = _write_url_file(
            tmp_path, ["# comment", "   ", "https://youtu.be/real"]
        )
        run_mock = mock.Mock(return_value=mock.Mock(returncode=0))
        monkeypatch.setattr(video_download.subprocess, "run", run_mock)
        _run_main(monkeypatch, ["video_download.py", str(url_file)])
        captured = capsys.readouterr()
        assert "Downloading 1 URL(s)" in captured.out
        run_mock.assert_called_once()

    def test_missing_url_file_exits_nonzero(self, tmp_path, monkeypatch):
        with pytest.raises(SystemExit) as exc:
            _run_main(
                monkeypatch, ["video_download.py", str(tmp_path / "missing.txt")]
            )
        assert exc.value.code == 1


class TestCliSurfaceUnchanged:
    def test_mp4_format_uses_video_selector(self, tmp_path, monkeypatch):
        url_file = _write_url_file(tmp_path, ["https://youtu.be/a"])
        run_mock = mock.Mock(return_value=mock.Mock(returncode=0))
        monkeypatch.setattr(video_download.subprocess, "run", run_mock)
        _run_main(
            monkeypatch,
            ["video_download.py", str(url_file), "--format", "mp4"],
        )
        cmd = run_mock.call_args[0][0]
        assert cmd[0] == "yt-dlp"
        assert "-f" in cmd
        assert "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]" in cmd

    def test_mp3_format_uses_audio_extraction(self, tmp_path, monkeypatch):
        url_file = _write_url_file(tmp_path, ["https://youtu.be/a"])
        run_mock = mock.Mock(return_value=mock.Mock(returncode=0))
        monkeypatch.setattr(video_download.subprocess, "run", run_mock)
        _run_main(
            monkeypatch,
            ["video_download.py", str(url_file), "--format", "mp3"],
        )
        cmd = run_mock.call_args[0][0]
        assert "-x" in cmd
        assert "--audio-format" in cmd
        assert "mp3" in cmd

    def test_output_flag_sets_destination(self, tmp_path, monkeypatch):
        url_file = _write_url_file(tmp_path, ["https://youtu.be/a"])
        out_dir = tmp_path / "out" / "sub"
        run_mock = mock.Mock(return_value=mock.Mock(returncode=0))
        monkeypatch.setattr(video_download.subprocess, "run", run_mock)
        _run_main(
            monkeypatch,
            ["video_download.py", str(url_file), "--output", str(out_dir)],
        )
        assert out_dir.is_dir()
        template = run_mock.call_args[0][0][
            run_mock.call_args[0][0].index("-o") + 1
        ]
        assert template.startswith(str(out_dir))

    def test_invalid_format_rejected(self, tmp_path, monkeypatch):
        url_file = _write_url_file(tmp_path, ["https://youtu.be/a"])
        with pytest.raises(SystemExit) as exc:
            _run_main(
                monkeypatch,
                ["video_download.py", str(url_file), "--format", "flac"],
            )
        assert exc.value.code == 2
