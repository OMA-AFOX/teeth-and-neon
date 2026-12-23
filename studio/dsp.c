// Small signal tools that are too slow in Python. Build: gcc -O3 -march=native -ffast-math -shared -fPIC dsp.c -o dsp.so -lm
#include <math.h>
#include <string.h>
#include <stdlib.h>
#define SR 44100.0
// state-variable filter with a moving cutoff. mode: 0 low, 1 band, 2 high
void svf(double*x,const double*fc,double q,int mode,long n){double a=0,b=0,k=1/q;for(long i=0;i<n;i++){double f=fc[i];if(f>19000)f=19000;if(f<20)f=20;double g=tan(M_PI*f/SR),a1=1/(1+g*(g+k)),a2=g*a1,a3=g*a2,v3=x[i]-b,v1=a1*a+a2*v3,v2=b+a2*a+a3*v3;a=2*v1-a;b=2*v2-b;x[i]=mode==0?v2:mode==1?v1*k:x[i]-k*v1-v2;}}
// stereo compressor, linked
void comp(double*l,double*r,double thr,double ratio,double att,double rel,double knee,long n){double e=0,ga=exp(-1/(att*SR)),gr=exp(-1/(rel*SR));for(long i=0;i<n;i++){double p=fmax(fabs(l[i]),fabs(r[i])),db=20*log10(p+1e-7),o=db-thr,c=o<=-knee?0:o>=knee?o*(1-1/ratio):(o+knee)*(o+knee)/(4*knee)*(1-1/ratio);double k=c>e?ga:gr;e=k*e+(1-k)*c;double g=pow(10,-e/20);l[i]*=g;r[i]*=g;}}
// look-ahead limiter
void limit(double*l,double*r,double ceil_,double rel,long n){long L=220;double*g=malloc(sizeof(double)*(n+L));for(long i=0;i<n;i++){double p=fmax(fabs(l[i]),fabs(r[i]));g[i]=p>ceil_?ceil_/p:1;}for(long i=n;i<n+L;i++)g[i]=1;double e=1,gr=exp(-1/(rel*SR));double*m=malloc(sizeof(double)*n);long*dq=malloc(sizeof(long)*(n+L));long h=0,t=0;for(long i=0;i<n+L;i++){while(t>h&&g[dq[t-1]]>=g[i])t--;dq[t++]=i;if(i>=L){while(dq[h]<i-L)h++;m[i-L]=g[dq[h]];}}
double*s=malloc(sizeof(double)*n);for(long i=0;i<n;i++){double t_=m[i];e=t_<e?t_:gr*e+(1-gr)*t_;s[i]=e;}double acc=0;for(long i=0;i<n;i++){acc+=s[i];if(i>=L)acc-=s[i-L];double q=acc/(i<L?i+1:L);l[i]*=q;r[i]*=q;}free(g);free(m);free(dq);free(s);}
// a plucked string: noise p (length P) round a damped loop
void string_(double*y,long n,double f,double damp,double bright,const double*p,long np){double per=SR/f-0.5;long N=(long)per;double fr=per-N;long M=N+4;double*b=calloc(M,sizeof(double));long w=0;double lp=0;for(long i=0;i<n;i++){long r0=(w-N+2*M)%M,r1=(r0-1+M)%M;double v=b[r0]*(1-fr)+b[r1]*fr;lp+=(v-lp)*bright;double o=(i<np?p[i]:0)+lp*damp;b[w]=o;w=(w+1)%M;y[i]=o;}free(b);}
// feedback-delay reverb, stereo in place (wet only)
void verb(double*l,double*r,double secs,double damp,long n){static const int D[8]={1687,1933,2053,2389,2647,2903,3181,3511};double*b[8];int w[8]={0};double lp[8]={0},g[8];for(int k=0;k<8;k++){b[k]=calloc(D[k],sizeof(double));g[k]=pow(10,-3.0*D[k]/SR/secs);}for(long i=0;i<n;i++){double o[8],s=0;for(int k=0;k<8;k++){double v=b[k][w[k]];lp[k]+=(v-lp[k])*damp;o[k]=lp[k]*g[k];s+=o[k];}s*=.25;double L=0,R=0;for(int k=0;k<8;k++){double in=(k&1?r[i]:l[i])+o[k]-s;b[k][w[k]]=in;if(++w[k]>=D[k])w[k]=0;if(k&1)R+=(k&2?-1:1)*o[k];else L+=(k&2?-1:1)*o[k];}l[i]=L*.4;r[i]=R*.4;}for(int k=0;k<8;k++)free(b[k]);}
