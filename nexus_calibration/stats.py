"""Binomial intervals for the single-ancilla P(0) outcome."""
import math
def wilson(k,n,z=1.959963984540054):
    if n<=0 or not 0<=k<=n: raise ValueError("need 0<=k<=n and n>0")
    p=k/n; d=1+z*z/n; c=p+z*z/(2*n); h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return max(0.0,(c-h)/d),min(1.0,(c+h)/d)
def clopper_pearson(k,n,alpha=0.05):
    if n<=0 or not 0<=k<=n: raise ValueError("need 0<=k<=n and n>0")
    from scipy.stats import beta
    lo=0.0 if k==0 else float(beta.ppf(alpha/2,k,n-k+1))
    hi=1.0 if k==n else float(beta.ppf(1-alpha/2,k+1,n-k))
    return lo,hi
def summarise(count_0,count_1):
    n=count_0+count_1; w=wilson(count_0,n); c=clopper_pearson(count_0,n)
    return {"p0_empirical":count_0/n,"ci95_wilson_low":w[0],"ci95_wilson_high":w[1],
            "ci95_clopper_pearson_low":c[0],"ci95_clopper_pearson_high":c[1]}
