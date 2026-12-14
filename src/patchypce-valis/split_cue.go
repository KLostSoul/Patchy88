package main

import (
	"bufio"
	"crypto/md5"
	"crypto/sha256"
	"encoding/hex"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"regexp"
	"strconv"
	"strings"
)

const rawSectorSize = 2352

var (
	cueFileLine  = regexp.MustCompile(`(?i)^FILE\s+"([^"]+)"\s+BINARY$`)
	cueTrackLine = regexp.MustCompile(`(?i)^TRACK\s+(\d{2})\s+(AUDIO|MODE1/2352)$`)
	cueIndexLine = regexp.MustCompile(`(?i)^INDEX\s+(00|01)\s+(\d+):(\d{2}):(\d{2})$`)
)

type splitDisc struct {
	cue    string
	tracks []string
}

func parseSplitCue(path string, expectedTimeline []string, expectedSize int64) (*splitDisc, error) {
	cue, err := os.Open(path)
	if err != nil {
		return nil, err
	}
	defer cue.Close()

	folder := filepath.Dir(path)
	disc := &splitDisc{cue: path}
	names := make(map[string]bool)
	var timeline []string
	var preceding, sectors int64
	var track int
	scanner := bufio.NewScanner(cue)
	for scanner.Scan() {
		line := strings.TrimSpace(strings.TrimPrefix(scanner.Text(), "\uFEFF"))
		if line == "" || strings.EqualFold(line, "CATALOG 0000000000000") ||
			strings.HasPrefix(strings.ToUpper(line), "REM ") {
			continue
		}
		if match := cueFileLine.FindStringSubmatch(line); match != nil {
			name := match[1]
			key := strings.ToLower(name)
			if len(disc.tracks) != track || !cleanFilename(name) || !strings.HasSuffix(key, ".bin") || names[key] {
				return nil, fmt.Errorf("분리 BIN의 FILE 항목이 올바르지 않습니다: %s", name)
			}
			trackPath := filepath.Join(folder, name)
			info, err := os.Lstat(trackPath)
			if err != nil {
				return nil, fmt.Errorf("트랙 파일을 열 수 없습니다: %s: %w", name, err)
			}
			if !info.Mode().IsRegular() || info.Size() == 0 || info.Size()%rawSectorSize != 0 {
				return nil, fmt.Errorf("2,352바이트 섹터로 된 BIN이 아닙니다: %s", name)
			}
			preceding += sectors
			sectors = info.Size() / rawSectorSize
			names[key] = true
			disc.tracks = append(disc.tracks, trackPath)
			continue
		}
		if match := cueTrackLine.FindStringSubmatch(line); match != nil {
			track++
			if len(disc.tracks) != track || match[1] != fmt.Sprintf("%02d", track) {
				return nil, fmt.Errorf("FILE마다 순서대로 트랙 한 개가 필요합니다: %s", line)
			}
			timeline = append(timeline, "TRACK "+match[1]+" "+strings.ToUpper(match[2]))
			continue
		}
		if match := cueIndexLine.FindStringSubmatch(line); match != nil {
			minute, minuteErr := strconv.ParseInt(match[2], 10, 32)
			second, _ := strconv.ParseInt(match[3], 10, 32)
			frame, _ := strconv.ParseInt(match[4], 10, 32)
			local := minute*4500 + second*75 + frame
			if minuteErr != nil || track == 0 || len(disc.tracks) != track || second >= 60 || frame >= 75 || local >= sectors {
				return nil, fmt.Errorf("잘못된 트랙 인덱스: %s", line)
			}
			absolute := preceding + local
			timeline = append(timeline, fmt.Sprintf("INDEX %s %02d:%02d:%02d", match[1], absolute/4500, absolute/75%60, absolute%75))
			continue
		}
		return nil, fmt.Errorf("지원하지 않는 CUE 항목: %s", line)
	}
	if err := scanner.Err(); err != nil {
		return nil, err
	}
	if track != 29 || len(disc.tracks) != track || (preceding+sectors)*rawSectorSize != expectedSize ||
		strings.Join(timeline, "\n") != strings.Join(expectedTimeline, "\n") {
		return nil, fmt.Errorf("29개 트랙의 모드, INDEX 00/01 또는 디스크 크기가 원본 기준과 다릅니다")
	}
	return disc, nil
}

// A scan hashes the concatenated stream without writing it. Apply uses the same
// stream to build and independently verify the temporary xdelta source.
func (disc *splitDisc) writeTo(output io.Writer) (fileHashes, error) {
	md5sum, sha := md5.New(), sha256.New()
	writer := io.MultiWriter(output, md5sum, sha)
	buffer := make([]byte, 1024*1024)
	var size int64
	for _, path := range disc.tracks {
		track, err := os.Open(path)
		if err != nil {
			return fileHashes{}, err
		}
		count, copyErr := io.CopyBuffer(writer, track, buffer)
		closeErr := track.Close()
		if copyErr != nil {
			return fileHashes{}, fmt.Errorf("%s: %w", path, copyErr)
		}
		if closeErr != nil {
			return fileHashes{}, closeErr
		}
		size += count
	}
	return fileHashes{
		Hashes: Hashes{MD5: hex.EncodeToString(md5sum.Sum(nil)), SHA256: hex.EncodeToString(sha.Sum(nil))},
		Size:   size,
	}, nil
}

func (e *Engine) findSplitDisc(folder string, items []os.DirEntry) (*splitDisc, error) {
	target := e.Manifest.Target["Japanese"]["bin"]
	expected := e.Manifest.Source["Japanese"]["bin"]
	cue, err := os.ReadFile(filepath.Join(e.Root, "extras", e.Manifest.Extras[0].Filename))
	if err != nil {
		return nil, err
	}
	var timeline []string
	for _, line := range strings.Split(string(cue), "\n") {
		line = strings.TrimSpace(line)
		if strings.HasPrefix(line, "TRACK ") || strings.HasPrefix(line, "INDEX ") {
			timeline = append(timeline, line)
		}
	}
	var problems []string
	for _, item := range items {
		if item.IsDir() || !strings.EqualFold(filepath.Ext(item.Name()), ".cue") ||
			strings.EqualFold(item.Name(), e.Manifest.Extras[0].Filename) {
			continue
		}
		disc, err := parseSplitCue(filepath.Join(folder, item.Name()), timeline, target.Size)
		if err == nil {
			var actual fileHashes
			actual, err = disc.writeTo(io.Discard)
			if err == nil && actual.Size == target.Size && hashEqual(actual, expected.Hashes) {
				return disc, nil
			}
			if err == nil {
				err = fmt.Errorf("통합 원본의 MD5 또는 SHA-256이 일치하지 않습니다")
			}
		}
		problems = append(problems, fmt.Sprintf("%s: %v", item.Name(), err))
	}
	if len(problems) == 0 {
		return nil, fmt.Errorf("원본 통합 BIN/IMG 또는 29개 분리 BIN을 참조하는 원본 CUE가 필요합니다")
	}
	return nil, fmt.Errorf("분리 BIN을 확인할 수 없습니다:\n%s", strings.Join(problems, "\n"))
}
