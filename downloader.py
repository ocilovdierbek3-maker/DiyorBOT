import yt_dlp
import os

def download_content(url, mode):
    # Создаем папку, если её нет
    if not os.path.exists('downloads'):
        os.makedirs('downloads')

    curr_dir = os.path.dirname(os.path.abspath(__file__))

    ydl_opts = {
        'ffmpeg_location': curr_dir,
        'outtmpl': 'downloads/%(id)s_%(now)s.%(ext)s',
        'noplaylist': True,
        'restrictfilenames': True,
        'quiet': True,
        'no_warnings': True,
    }

    if mode == "video":
        ydl_opts['format'] = 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best'
        ydl_opts['merge_output_format'] = 'mp4'
    elif mode == "audio":
        ydl_opts['format'] = 'bestaudio/best'
        ydl_opts['postprocessors'] = [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }]
    elif mode == "photo":
        ydl_opts['format'] = 'all'

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        # Если это не ссылка, ищем на YouTube
        final_url = url if url.startswith("http") else f"ytsearch1:{url}"
        info = ydl.extract_info(final_url, download=True)
        
        file_list = []
        # Если в посте много файлов (карусель)
        if 'entries' in info:
            for entry in info['entries']:
                file_list.append(ydl.prepare_filename(entry))
        else:
            filename = ydl.prepare_filename(info)
            if mode == "audio":
                # Корректируем расширение для аудио
                filename = os.path.splitext(filename)[0] + ".mp3"
            file_list.append(filename)
            
        return file_list