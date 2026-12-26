FROM node:22-slim AS frontend
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.13-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 HF_HOME=/opt/huggingface
WORKDIR /app
COPY requirements-mtr.txt ./
# The CPU build of torch saves several gigabytes. Test tools are not needed to run the site.
ARG TORCH_INDEX=https://download.pytorch.org/whl/cpu
RUN grep '^torch==' requirements-mtr.txt > /tmp/torch.txt \
 && grep -vE '^(torch|pytest|httpx|playwright)==' requirements-mtr.txt > /tmp/requirements.txt \
 && pip install --no-cache-dir --index-url "$TORCH_INDEX" --extra-index-url https://pypi.org/simple -r /tmp/torch.txt \
 && pip install --no-cache-dir -r /tmp/requirements.txt
# The model becomes a part of the image, so later starts need no internet.
COPY services/__init__.py services/search.py services/retrieval.py ./services/
RUN python -c "from services.search import model; model()"
ENV HF_HUB_OFFLINE=1
COPY services/ ./services/
COPY search_metrics/ ./search_metrics/
COPY datasets/ ./datasets/
COPY --from=frontend /frontend/dist ./frontend/dist
RUN useradd --system pkb && chown -R pkb /opt/huggingface
USER pkb
EXPOSE 8002
CMD ["python", "-m", "services.start"]
