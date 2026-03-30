FROM python:3.12-slim

RUN pip install --no-cache-dir pymupdf opencv-python-headless numpy

WORKDIR /data

COPY sign_pdf.py /usr/local/bin/sign_pdf.py
RUN chmod +x /usr/local/bin/sign_pdf.py

ENTRYPOINT ["python", "/usr/local/bin/sign_pdf.py"]
