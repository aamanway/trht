import subprocess, multiprocessing as mp, sys
sys.path.insert(0, '.')
from scenes import render, TOTAL, W, H, FPS
def fr(i): return render(i / FPS)
if __name__ == '__main__':
    n = int(TOTAL * FPS)
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', 'music.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium',
                           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'film.mp4'], stdin=subprocess.PIPE)
    with mp.Pool(4) as p:
        for k, b in enumerate(p.imap(fr, range(n), chunksize=8)):
            ff.stdin.write(b)
            if k % 600 == 0: print(k, '/', n, flush=True)
    ff.stdin.close(); ff.wait(); print('done', n)
