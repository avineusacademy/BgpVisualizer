# Stage 1: Build bgpdump from source
FROM debian:bookworm-slim AS bgpdump-builder

# Install build dependencies including zlib and bzip2 support
RUN apt-get update && apt-get install -y \
    build-essential git autoconf automake libtool pkg-config \
    zlib1g-dev libbz2-dev

# Clone and build bgpdump
WORKDIR /bgpdump
RUN git clone https://github.com/RIPE-NCC/bgpdump.git . && \
    ./bootstrap.sh && \
    ./configure && \
    make && \
    make install DESTDIR=/install

# Stage 2: Final runtime image
FROM python:3.11-slim

WORKDIR /app

# Optionally, if you want only tests folder copied:
COPY tests /app/tests

# Install runtime dependencies
RUN apt-get update && apt-get install -y libpcap0.8 tshark && \
    pip install --no-cache-dir \
        streamlit uvicorn networkx pyvis pandas scapy matplotlib pytest pyshark

# Copy bgpdump binary from the builder
COPY --from=bgpdump-builder /install/usr/local/bin/bgpdump /usr/local/bin/

# Copy application code
COPY . /app

# Expose Streamlit default port
EXPOSE 8501

# Default command to run the app
CMD ["streamlit", "run", "main.py", "--server.port=8501", "--server.address=0.0.0.0"]
