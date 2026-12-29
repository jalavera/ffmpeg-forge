/* Live sound of FFmpeg Forge outside Windows: the waveOut calls on top of AudioQueue (macOS) or ALSA (Linux).
 * This is the sound part of Source/unix/forgenative.c of FFmpeg Forge 5.0 for macOS, unchanged (GNU GPL v3, FFmpeg Forge contributors).
 * FFmpegForge.exe.config makes Mono load it in place of winmm.dll. */
#define _GNU_SOURCE
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
#include <unistd.h>
#include <dlfcn.h>
#include <stdint.h>
typedef void *P;

/* ---------------------------------------------------------------- sound */
typedef struct { short tag, ch; int rate, avg; short align, bits, cb; } WF;
typedef struct { P data; int len, rec; P user; int flags, loops; P next, res; } WH;
typedef struct { int type, val, p; } MMT;
#define QN 64
typedef struct { pthread_mutex_t m; pthread_cond_t c; pthread_t t; WH *q[QN]; int head, tail, stop, reset, align, rate, ch, started; long long bytes; P pcm; } W;
static void done(WH *h) { __atomic_store_n(&h->flags, (h->flags | 1) & ~16, __ATOMIC_SEQ_CST); }
#ifdef __APPLE__
typedef struct { double rate; uint32_t fmt, flags, bpp, fpp, bpf, ch, bits, r; } ASBD;
typedef struct { uint32_t cap; P data; uint32_t size; P user; uint32_t dcap; P d; uint32_t dn; } AQB;
typedef struct { double sample; uint64_t host; double scalar; uint64_t wc; char smpte[24]; uint32_t flags, r; } ATS;
static P aq(const char *n) { static P h; if (!h) h = dlopen("/System/Library/Frameworks/AudioToolbox.framework/AudioToolbox", RTLD_NOW); return h ? dlsym(h, n) : 0; }
static void cb(P user, P q, AQB *b) { WH *h = (WH *)b->user; int (*fr)(P, AQB *) = (int (*)(P, AQB *))aq("AudioQueueFreeBuffer"); (void)user; if (h) done(h); if (fr) fr(q, b); }
int waveOutOpen(P *o, int dev, WF *f, P a, P b, int fl)
{
    int (*mk)(ASBD *, P, P, P, P, uint32_t, P *) = (int (*)(ASBD *, P, P, P, P, uint32_t, P *))aq("AudioQueueNewOutput"); ASBD d; W *w; (void)dev; (void)a; (void)b; (void)fl; if (!mk) return 1;
    memset(&d, 0, sizeof d); d.rate = f->rate; d.fmt = 0x6C70636D; d.flags = 4 | 8; d.bpp = d.bpf = f->align; d.fpp = 1; d.ch = f->ch; d.bits = f->bits; w = calloc(1, sizeof *w); w->align = f->align; if (mk(&d, (P)cb, w, 0, 0, 0, &w->pcm)) { free(w); return 1; } *o = w; return 0;
}
int waveOutWrite(W *w, WH *h, int n)
{
    int (*al)(P, uint32_t, AQB **) = (int (*)(P, uint32_t, AQB **))aq("AudioQueueAllocateBuffer"); int (*en)(P, AQB *, uint32_t, P) = (int (*)(P, AQB *, uint32_t, P))aq("AudioQueueEnqueueBuffer"); int (*st)(P, P) = (int (*)(P, P))aq("AudioQueueStart"); AQB *b; (void)n;
    if (al(w->pcm, h->len, &b)) { done(h); return 1; } memcpy(b->data, h->data, h->len); b->size = h->len; b->user = h; h->flags = (h->flags & ~1) | 16; w->bytes += h->len; if (en(w->pcm, b, 0, 0)) { done(h); return 1; } if (!w->started && w->bytes >= 2 * h->len) { w->started = 1; st(w->pcm, 0); } return 0;
}
int waveOutReset(W *w) { int (*sp)(P, unsigned char) = (int (*)(P, unsigned char))aq("AudioQueueStop"); w->started = 0; return sp(w->pcm, 1); }
int waveOutClose(W *w) { int (*di)(P, unsigned char) = (int (*)(P, unsigned char))aq("AudioQueueDispose"); di(w->pcm, 1); free(w); return 0; }
int waveOutGetPosition(W *w, MMT *t, int n)
{
    int (*ct)(P, P, ATS *, unsigned char *) = (int (*)(P, P, ATS *, unsigned char *))aq("AudioQueueGetCurrentTime"); ATS s; double v = 0; (void)n; memset(&s, 0, sizeof s); if (w->started && !ct(w->pcm, 0, &s, 0) && s.sample > 0) v = s.sample; if (t->type == 2) t->val = (int)v; else { t->type = 4; t->val = (int)(v * w->align); } return 0;
}
#else
static P al(const char *n) { static P h; if (!h) h = dlopen("libasound.so.2", RTLD_NOW); return h ? dlsym(h, n) : 0; }
static P run(P x)
{
    W *w = x; long (*wr)(P, P, unsigned long) = (long (*)(P, P, unsigned long))al("snd_pcm_writei"); int (*rc)(P, int, int) = (int (*)(P, int, int))al("snd_pcm_recover");
    for (;;)
    {
        WH *h; char *p; long n; pthread_mutex_lock(&w->m); while (w->head == w->tail && !w->stop) pthread_cond_wait(&w->c, &w->m); if (w->stop) { pthread_mutex_unlock(&w->m); return 0; } h = w->q[w->head % QN]; w->head++; pthread_mutex_unlock(&w->m);
        p = h->data; n = h->len / w->align; while (n > 0 && !w->reset && !w->stop) { long k = wr(w->pcm, p, n); if (k < 0) { if (rc(w->pcm, (int)k, 1) < 0) { usleep((useconds_t)(n * 1000000.0 / w->rate)); break; } continue; } p += k * w->align; n -= k; w->bytes += k * w->align; } done(h);
    }
}
int waveOutOpen(P *o, int dev, WF *f, P a, P b, int fl)
{
    int (*op)(P *, const char *, int, int) = (int (*)(P *, const char *, int, int))al("snd_pcm_open"); int (*sp)(P, int, int, unsigned, unsigned, int, unsigned) = (int (*)(P, int, int, unsigned, unsigned, int, unsigned))al("snd_pcm_set_params"); W *w; (void)dev; (void)a; (void)b; (void)fl; if (!op || !sp) return 1;
    w = calloc(1, sizeof *w); w->align = f->align; w->rate = f->rate; if (op(&w->pcm, "default", 0, 0) < 0) { free(w); return 1; } if (sp(w->pcm, 2, 3, f->ch, f->rate, 1, 100000) < 0) { int (*cl)(P) = (int (*)(P))al("snd_pcm_close"); cl(w->pcm); free(w); return 1; }
    pthread_mutex_init(&w->m, 0); pthread_cond_init(&w->c, 0); pthread_create(&w->t, 0, run, w); *o = w; return 0;
}
int waveOutWrite(W *w, WH *h, int n) { (void)n; pthread_mutex_lock(&w->m); h->flags = (h->flags & ~1) | 16; w->q[w->tail % QN] = h; w->tail++; pthread_cond_signal(&w->c); pthread_mutex_unlock(&w->m); return 0; }
int waveOutReset(W *w) { int (*dr)(P) = (int (*)(P))al("snd_pcm_drop"); pthread_mutex_lock(&w->m); w->reset = 1; w->stop = 1; pthread_cond_signal(&w->c); pthread_mutex_unlock(&w->m); dr(w->pcm); pthread_join(w->t, 0); while (w->head != w->tail) done(w->q[w->head++ % QN]); return 0; }
int waveOutClose(W *w) { int (*cl)(P) = (int (*)(P))al("snd_pcm_close"); if (!w->stop) waveOutReset(w); cl(w->pcm); free(w); return 0; }
int waveOutGetPosition(W *w, MMT *t, int n)
{
    int (*dl)(P, long *) = (int (*)(P, long *))al("snd_pcm_delay"); long d = 0; long long v; (void)n; if (dl(w->pcm, &d) < 0) d = 0; v = w->bytes - (long long)d * w->align; if (v < 0) v = 0; if (t->type == 2) t->val = (int)(v / w->align); else { t->type = 4; t->val = (int)v; } return 0;
}
#endif
int waveOutPrepareHeader(P w, WH *h, int n) { (void)w; (void)n; h->flags |= 2; return 0; }
int waveOutUnprepareHeader(P w, WH *h, int n) { (void)w; (void)n; h->flags &= ~2; return 0; }
