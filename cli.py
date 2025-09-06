import os
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed

# Pastas de entrada e saída
INPUT_DIR = "data"
OUTPUT_DIR = "output"

# Extensões de vídeo aceitas
VIDEO_EXT = {".mp4", ".mkv", ".avi", ".mov"}

# Função para processar um vídeo
def process_video(input_path, output_path):
    os.makedirs(output_path, exist_ok=True)

    playlist = os.path.join(output_path, "playlist.m3u8")
    segment_pattern = os.path.join(output_path, "segment_%03d.ts")

    cmd = [
        "ffmpeg",
        "-i", input_path,
        "-c:v", "libx264",
        "-c:a", "aac",
        "-f", "hls",
        "-hls_time", "10",
        "-hls_list_size", "0",
        "-hls_segment_filename", segment_pattern,
        playlist,
        "-y"  # sobrescrever sem perguntar
    ]

    try:
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"[OK] {input_path} -> {playlist}")
    except subprocess.CalledProcessError:
        print(f"[ERRO] Falha ao processar {input_path}")

# Função para varrer as pastas
def find_videos():
    videos = []
    for root, _, files in os.walk(INPUT_DIR):
        for file in files:
            ext = os.path.splitext(file)[1].lower()
            if ext in VIDEO_EXT:
                input_path = os.path.join(root, file)

                # cria saída equivalente em OUTPUT_DIR
                relative = os.path.relpath(root, INPUT_DIR)
                output_path = os.path.join(OUTPUT_DIR, relative, os.path.splitext(file)[0])

                videos.append((input_path, output_path))
    return videos

def main():
    videos = find_videos()
    print(f"🔎 Encontrados {len(videos)} vídeos para processar")

    # executa em paralelo
    with ThreadPoolExecutor(max_workers=os.cpu_count()) as executor:
        futures = [executor.submit(process_video, inp, out) for inp, out in videos]
        for f in as_completed(futures):
            pass

if __name__ == "__main__":
    main()
