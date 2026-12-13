"""The Insects wordmark. Use the distributed mask for matching renders."""
from functools import lru_cache
from pathlib import Path
import sys

import numpy as np

here = Path(__file__).resolve().parent
if __name__ == '__main__':
    sys.path.insert(0, str(here.parent))
from cinematography import finish as grade

mask_file = here / 'title.npz'


@lru_cache(maxsize=3)
def wordmark(width):
    with np.load(mask_file) as masks:
        return masks[str(width)].astype('f') / 255


def text_overlay(image, frame):
    title = wordmark(image.shape[1]) if 289 <= frame <= 432 else None
    return grade.text_overlay(image, frame, title=title)


def finish(image, frame):
    grade.finish(image, frame, supers=False)
    return text_overlay(image, frame)


if __name__ == '__main__':
    # Only rebuilding the masks needs Pillow, Pycairo and the URW fonts.
    from cinematography.lettering import line

    masks = {}
    for width in (480, 960, 1280, 1920, 3840):
        height = width * 9 // 16
        title = line(width, height, 'INSECTS', 'NimbusRoman-Regular',
                     height * .18, width * .5, height * .516, .20)
        masks[str(width)] = np.asarray(title)
    np.savez_compressed(mask_file, **masks)
