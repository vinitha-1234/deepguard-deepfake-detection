from bing_image_downloader import downloader

# download real faces
downloader.download(
    "real human face portrait",
    limit=120,
    output_dir="dataset/train",
    adult_filter_off=True,
    force_replace=False
)

# download fake / AI faces
downloader.download(
    "deepfake face",
    limit=120,
    output_dir="dataset/train",
    adult_filter_off=True,
    force_replace=False
)