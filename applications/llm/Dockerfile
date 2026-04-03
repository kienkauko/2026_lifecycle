FROM nvidia/cuda:12.2.0-devel-ubuntu22.04

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 \
    python3-pip \
    build-essential \
    cmake \
    ninja-build \
    tini \
    && rm -rf /var/lib/apt/lists/*

RUN ln -s /usr/bin/python3 /usr/bin/python

# Create the libcuda.so.1 symlink
RUN ln -s /usr/local/cuda/lib64/stubs/libcuda.so /usr/local/cuda/lib64/stubs/libcuda.so.1

# Add stubs to ldconfig so linker can find them
RUN echo "/usr/local/cuda/lib64/stubs" > /etc/ld.so.conf.d/cuda-stubs.conf && ldconfig

COPY . .

RUN CMAKE_ARGS="-DGGML_CUDA=on" \
    pip install --no-cache-dir llama-cpp-python

# Remove the stubs from ldconfig after build (so runtime uses real driver)
RUN rm /etc/ld.so.conf.d/cuda-stubs.conf && ldconfig

RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8000

ENTRYPOINT ["/usr/bin/tini", "-g", "--"]

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "1", "--timeout", "3000", "--graceful-timeout", "5", "--access-logfile", "-", "--error-logfile", "-", "main:app"]
