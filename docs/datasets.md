# Datasets

Public Valorant data that could help train the models. Checked on 2026-12-28 from the dataset pages and about 20 sample images. Nothing has been downloaded or used yet.

## Shortlist: minimap reader

| Dataset | Images | Labels | License |
|---|---|---|---|
| [Valorant Map Analyser](https://universe.roboflow.com/dissertation-4cnjk/valorant-map-analyser) by Dissertation | 1,330 | Agents marked player, friendly or enemy, plus dead, last seen, spike and planted spike | CC BY 4.0 |
| [valorant-minimap-detection](https://universe.roboflow.com/daniel-atlo4/valorant-minimap-detection-pb2su) by daniel | 553 | 26 agents, with no friendly or enemy | CC BY 4.0 |
| [Valorant Heat Map](https://universe.roboflow.com/gentelmatesheatmap/valorant-heat-map) by GentelMatesHeatMap | 188 | Attacker, defender, player position | CC BY 4.0 |

**First choice: Valorant Map Analyser.** Its labels match slots the tool already has: the player's spot, teammates' spots, enemies seen and the spike.

Fix these before training on it:
1. Split it again by video. Frames from the same video are in both its training and test sets, which makes scores look too good.
2. Merge duplicate names, such as `spike` and `Spike`, or `sova_player` and `SovaPlayer`.
3. Look for missing boxes. Some visible icons aren't labeled.
4. Merge its 46 classes into 7: player, friendly, enemy, dead, last seen, spike, planted spike.

**Plan:** start from a pretrained RF-DETR Small, fine-tune on this set, then on 100 to 200 of my own labeled minimaps. Test only on my own matches.

## Maybe later

| Dataset | Size | Why not now | License |
|---|---|---|---|
| [valorant-object-detection](https://huggingface.co/datasets/keremberke/valorant-object-detection) by keremberke | 9,898 images | Main screen only: enemy, teammate, dropped spike, planted spike. From 2022, shrunk to 416 x 416 | CC BY 4.0 |
| [VCT 2024 Pacific and EMEA round data](https://ieee-dataport.org/documents/valorant-champions-tour-2024-pacific-and-emea-round-data) by David Wang | 1,301 rounds | Economy, ultimates and winners. Its listed fields have no positions or decisions, and it needs an IEEE DataPort subscription | CC BY 4.0 |

## Skipped

- [ValorantYolov8](https://universe.roboflow.com/nanjing-university-eotbh/valorantyolov8): its class names are leftover export text, so the labels can't be trusted.

## Data I have to make

- **Alive or dead images:** no public set found. About 600 labeled frames from my own ranked games.
- **Pro decisions:** no public set found. These are tagged by hand in [data/pro_rounds.csv](../data/pro_rounds.csv).

## Before using any dataset

1. Check the license again on its page. CC BY 4.0 means crediting the author.
2. Look at 50 images for wrong labels, old screens and missing agents.
3. Keep the images out of Git.
4. Never report its own score as the tool's accuracy. Only results on my own matches count.
