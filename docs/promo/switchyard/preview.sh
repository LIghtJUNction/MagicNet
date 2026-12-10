#!/bin/sh
set -eu
# An intentional editorial loop. The cut returns from Direct to all three apps.
film=${1:-magicnet-switchyard.mp4}
gif=magicnet-switchyard-preview.gif
ffmpeg -v error -y -filter_complex_threads 2 -threads 2 -ss 4.4 -i "$film" -an -t 6 -filter_complex \
 "[0:v]fps=15,scale=768:432:flags=lanczos,gblur=sigma=0.5,split[v][p];[p]palettegen=max_colors=160:stats_mode=full:reserve_transparent=0[pal];[v][pal]paletteuse=dither=none:diff_mode=rectangle" \
 -loop 0 "$gif"
ffprobe -v error -select_streams v -count_frames -show_entries stream=width,height,nb_read_frames,duration "$gif"
wc -c "$gif"
