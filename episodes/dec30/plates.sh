set -eu
i=5
for sheet in ice route deep boston gallery; do
    for x in 2 542 1082; do
        magick art/$sheet.png -crop 535x966+${x}+2 +repage -resize '1080x1920^' -gravity center -extent 1080x1920 -alpha off PNG24:art/p$i.png
        i=$((i+1))
    done
done
for part in '0 0 plates' '1 559 plates' '2 1117 objects' '3 0 objects' '4 559 objects'; do
    set -- $part
    magick art/$3.png -crop 554x940+$2+0 +repage -resize '1080x1920^' -gravity center -extent 1080x1920 -alpha off PNG24:art/p$1.png
done
