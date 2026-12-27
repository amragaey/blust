/* Minimal closed-loop HTTP/1.1 keep-alive load generator for loopback benchmarks.
 * usage: load PORT PATH CONNECTIONS REQUESTS
 * prints: rps p50_ms p95_ms p99_ms failed non2xx cpu_fraction_of_one_core */
#include <arpa/inet.h>
#include <netinet/tcp.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <sys/resource.h>
#include <time.h>
#include <unistd.h>

static int port, total;
static char request[512];
static double *latency;
static int next_index, failed, non2xx;

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec / 1e9;
}

static int dial(void) {
    int fd = socket(AF_INET, SOCK_STREAM, 0), one = 1;
    struct sockaddr_in a = {.sin_family = AF_INET, .sin_port = htons(port)};
    a.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    if (connect(fd, (struct sockaddr *)&a, sizeof a) != 0) { close(fd); return -1; }
    setsockopt(fd, IPPROTO_TCP, TCP_NODELAY, &one, sizeof one);
    return fd;
}

/* Returns the status code, or -1 on any transport or framing problem. */
static int exchange(int fd) {
    char buf[4096];
    size_t len = 0, want = 0, sent = 0, n = strlen(request);
    while (sent < n) {
        ssize_t w = write(fd, request + sent, n - sent);
        if (w <= 0) return -1;
        sent += w;
    }
    for (;;) {
        ssize_t r = read(fd, buf + len, sizeof buf - 1 - len);
        if (r <= 0) return -1;
        len += r;
        buf[len] = 0;
        if (!want) {
            char *end = strstr(buf, "\r\n\r\n"), *cl = strcasestr(buf, "\r\nContent-Length:");
            if (!end) continue;
            if (!cl || cl > end) return -1;
            want = (end + 4 - buf) + strtoul(cl + 17, NULL, 10);
        }
        if (len >= want) return atoi(buf + 9);
    }
}

static void *worker(void *unused) {
    int fd = dial();
    for (;;) {
        int i = __atomic_fetch_add(&next_index, 1, __ATOMIC_RELAXED);
        if (i >= total) break;
        double start = now();
        int status = fd < 0 ? -1 : exchange(fd);
        latency[i] = (now() - start) * 1000;
        if (status < 0) {
            __atomic_fetch_add(&failed, 1, __ATOMIC_RELAXED);
            if (fd >= 0) close(fd);
            fd = dial();
        } else if (status < 200 || status > 299) {
            __atomic_fetch_add(&non2xx, 1, __ATOMIC_RELAXED);
        }
    }
    if (fd >= 0) close(fd);
    return unused;
}

static int by_value(const void *a, const void *b) {
    double d = *(const double *)a - *(const double *)b;
    return (d > 0) - (d < 0);
}

int main(int argc, char **argv) {
    if (argc != 5) return fprintf(stderr, "usage: load PORT PATH CONNECTIONS REQUESTS\n"), 2;
    port = atoi(argv[1]);
    int conns = atoi(argv[3]);
    total = atoi(argv[4]);
    if (conns < 1 || conns > 512 || total < 1) return 2;
    snprintf(request, sizeof request, "GET %s HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n", argv[2]);
    latency = calloc(total, sizeof *latency);
    pthread_t threads[512];
    double start = now();
    for (int i = 0; i < conns; i++) pthread_create(&threads[i], NULL, worker, NULL);
    for (int i = 0; i < conns; i++) pthread_join(threads[i], NULL);
    double wall = now() - start;
    struct rusage u;
    getrusage(RUSAGE_SELF, &u);
    double cpu = u.ru_utime.tv_sec + u.ru_stime.tv_sec + (u.ru_utime.tv_usec + u.ru_stime.tv_usec) / 1e6;
    qsort(latency, total, sizeof *latency, by_value);
    printf("%.0f %.3f %.3f %.3f %d %d %.2f\n", (total - failed) / wall, latency[total / 2],
           latency[(int)(total * 0.95)], latency[(int)(total * 0.99)], failed, non2xx, cpu / wall);
    return 0;
}
