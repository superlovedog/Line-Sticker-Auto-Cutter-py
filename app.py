import streamlit as st
from PIL import Image
import zipfile
import io
import os

# 設定網頁標題
st.set_page_config(page_title="LINE 貼圖快速裁切工具", page_icon="🎨")
st.title("🐶 小狗寶貝的 LINE 貼圖裁切神器 ✨")
st.write("上傳圖片，奈奈寶貝自動幫你搞定規格並打包成 ZIP 唷！💖")

# 1. 核心處理函數：自動縮放、置中、補透明底
def process_image(image_file, target_size):
    img = Image.open(image_file).convert("RGBA")
    # 等比例縮放
    img.thumbnail(target_size, Image.Resampling.LANCZOS)
    # 建立畫布
    new_img = Image.new("RGBA", target_size, (0, 0, 0, 0))
    # 置中貼上
    upper_left = (
        (target_size[0] - img.size[0]) // 2,
        (target_size[1] - img.size[1]) // 2
    )
    new_img.paste(img, upper_left)
    return new_img

# 2. 建立上傳介面
col1, col2 = st.columns(2)
with col1:
    main_img = st.file_uploader("1. 上傳封面圖 (main)", type=["png", "jpg", "jpeg"])
with col2:
    tab_img = st.file_uploader("2. 上傳標籤圖 (tab)", type=["png", "jpg", "jpeg"])

st.divider()
stickers = st.file_uploader("3. 上傳貼圖組 (可多選，需為 8 的倍數)", type=["png", "jpg", "jpeg"], accept_multiple_files=True)

if st.button("🌟 開始製作並下載 ZIP 檔案 🌟"):
    if not stickers or not main_img or not tab_img:
        st.error("小狗寶貝～圖片還沒傳齊全唷！(っ´ω`c)")
    else:
        # 建立記憶體內的 ZIP 檔
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "a", zipfile.ZIP_DEFLATED, False) as zip_file:
            
            # 處理封面圖 (240x240)
            main_processed = process_image(main_img, (240, 240))
            img_byte = io.BytesIO()
            main_processed.save(img_byte, format='PNG')
            zip_file.writestr("main.png", img_byte.getvalue())

            # 處理標籤圖 (96x74)
            tab_processed = process_image(tab_img, (96, 74))
            img_byte = io.BytesIO()
            tab_processed.save(img_byte, format='PNG')
            zip_file.writestr("tab.png", img_byte.getvalue())

            # 處理貼圖組 (320x270)
            for i, sticker in enumerate(stickers):
                # 檔名自動編號 01.png, 02.png...
                filename = f"{str(i+1).zfill(2)}.png"
                sticker_processed = process_image(sticker, (320, 270))
                img_byte = io.BytesIO()
                sticker_processed.save(img_byte, format='PNG')
                zip_file.writestr(filename, img_byte.getvalue())

        st.success("✅ 處理完成了！奈奈寶貝真棒～(๑´ڡ`๑)")
        st.download_button(
            label="🎁 點我下載貼圖壓縮包 (ZIP)",
            data=zip_buffer.getvalue(),
            file_name="line_stickers.zip",
            mime="application/zip"
        )