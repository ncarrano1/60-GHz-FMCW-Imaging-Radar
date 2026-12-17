/* Inner loops for the imaging simulation. Built automatically by radarsim.py. */
#include <math.h>
#include <string.h>
#define C0 299792458.0

/* Raw FMCW echoes after mixing.
 * obj:   np surface points (x,y,z) sharing one outward normal n (flat target)
 * pos:   nk radar positions (x,y,z)
 * out:   nk x nf complex samples, one per frequency step f0 + m*df            */
void echo(int np, const float *obj, const float *n, int nk, const double *pos,
          int nf, double f0, double df, float *out) {
    memset(out, 0, sizeof(float) * 2 * (size_t)nk * nf);
    #pragma omp parallel for schedule(dynamic, 64)
    for (int k = 0; k < nk; k++) {
        float *o = out + 2 * (size_t)k * nf;
        for (int i = 0; i < np; i++) {
            double dx = pos[3*k] - obj[3*i], dy = pos[3*k+1] - obj[3*i+1], dz = pos[3*k+2] - obj[3*i+2];
            double R = sqrt(dx*dx + dy*dy + dz*dz);
            double c = (dx*n[0] + dy*n[1] + dz*n[2]) / R;
            if (c <= 0) continue;                       /* facing away from the radar */
            double g = dz / R, a = c * g * g / (R * R); /* antenna pattern and spreading loss */
            double p = -4 * M_PI * f0 * R / C0, d = -4 * M_PI * df * R / C0;
            float cr = a * cos(p), ci = a * sin(p), sr = cos(d), si = sin(d);
            for (int m = 0; m < nf; m++) {
                o[2*m] += cr; o[2*m+1] += ci;
                float t = cr * sr - ci * si; ci = cr * si + ci * sr; cr = t;
            }
        }
    }
}

/* Backprojection onto a W x W image plane at height z.
 * rc: nk x nr range-compressed profiles with bin size dr; w: weight per position */
void backproject(int nk, const double *pos, const float *w, int nr, double dr, const float *rc,
                 double f0, int W, double x0, double step, double z, float *img) {
    memset(img, 0, sizeof(float) * 2 * W * W);
    double kk = 4 * M_PI * f0 / C0;
    #pragma omp parallel for schedule(dynamic, 4)
    for (int j = 0; j < W; j++)
        for (int k = 0; k < nk; k++) {
            const float *s = rc + 2 * (size_t)k * nr;
            float *o = img + 2 * (size_t)j * W;
            for (int i = 0; i < W; i++) {
                double X = x0 + i*step - pos[3*k], Y = x0 + j*step - pos[3*k+1], Z = z - pos[3*k+2];
                double R = sqrt(X*X + Y*Y + Z*Z), b = R / dr;
                int m = (int)b;
                if (m + 1 >= nr) continue;
                float f = b - m;
                float re = s[2*m] * (1-f) + s[2*m+2] * f, im = s[2*m+1] * (1-f) + s[2*m+3] * f;
                double p = kk * R;
                float c = w[k] * cos(p), t = w[k] * sin(p);
                o[2*i] += re * c - im * t; o[2*i+1] += re * t + im * c;
            }
        }
}
