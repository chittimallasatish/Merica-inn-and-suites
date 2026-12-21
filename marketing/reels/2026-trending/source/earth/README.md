Earth fly-in for Operation Bag Part 1 (map scene, 11.4-18.4 s).
1. pick.py / pick_tx (pick.py with picks_tx.json, months 2025/10-11): lowest-cloud Sentinel-2 L2A scenes from the public AWS bucket sentinel-cogs.
2. mosaic.py (East Texas, 0.002 deg) and mosaic_tx.py (Texas, 0.008 deg) build raw mosaics; hires.py cuts 40 m and 10 m crops of tile 14SQB around Wills Point.
3. build_layers.py: Texas/East Texas layers keep NASA Blue Marble colour + Sentinel detail; close-ups are true colour matched to the layer above.
4. fly.py start end outdir: ray-traced globe (Blue Marble texture from three-globe examples, procedural Arctic ice), 210 frames at 2160x3840 + label positions. ~10 s/frame; run at most 3 in parallel (memory).
bag.js setEarth() loads the frames from /home/user/work/earth/frames during render.
Imagery: NASA Blue Marble; contains modified Copernicus Sentinel data 2025.
