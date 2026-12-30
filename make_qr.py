"""
生成永久文献目录网址的高清二维码（用于展板右下角替换）
用法：
  python make_qr.py https://你的用户名.github.io/cao-lab-papers/
"""
import sys, os
import qrcode

URL = sys.argv[1] if len(sys.argv) > 1 else "https://caolab-upc.github.io/papers/"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "文献目录永久二维码.png")

qr = qrcode.QRCode(
    version=None,
    error_correction=qrcode.constants.ERROR_CORRECT_H,
    box_size=14,
    border=2,
)
qr.add_data(URL)
qr.make(fit=True)
img = qr.make_image(fill_color="#082752", back_color="white")
img.save(OUT)
print(f"✅ 已生成高清二维码：{OUT}")
print(f"🔗 扫码跳转网址：{URL}")
