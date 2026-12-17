import json, math, random
from pathlib import Path

random.seed(26016)
G = 9.81
SIGMA = 5.670374419e-8
items=[]

def fmt(x):
    ax=abs(x)
    if ax==0: return '0'
    if ax>=10000 or ax<0.001: return f'{x:.3g}'
    if ax>=100: return f'{x:.1f}'.rstrip('0').rstrip('.')
    if ax>=10: return f'{x:.3f}'.rstrip('0').rstrip('.')
    return f'{x:.4f}'.rstrip('0').rstrip('.')

def add(world,title,q,ans,unit,why,serial, tol=None):
    ans=float(ans)
    typ='mcq' if serial%4==0 else 'nat'  # predominantly numerical-answer type
    entry={'world':world,'title':title,'level':'GATE+ · DIFFICULT','q':q,'type':typ,'answer':ans,'unit':unit,
           'tol':tol if tol is not None else max(abs(ans)*0.012, 1e-5), 'why':why,
           'source':'advanced-numerical'}
    if typ=='mcq':
        # Plausible nearby numerical distractors; the full worked solution is retained below.
        factors=[0.82,1.18,0.67]
        vals=[ans*f for f in factors]
        # Slightly vary distractors to avoid a mechanical choice pattern.
        vals=[v*(1+((serial+j)%3-1)*0.012) for j,v in enumerate(vals)]
        choices=[fmt(v)+' '+unit for v in vals]
        correct=serial%4
        choices.insert(correct,fmt(ans)+' '+unit)
        entry['a']=choices
        entry['c']=correct
    items.append(entry)

# Each world has ten multi-step numerical archetypes, each evaluated over ten distinct data sets.
for k in range(10):
    s=k+1
    # 0 Strength of Materials
    P=(42+3*s)*1000; L1=1.15+0.045*s; L2=.72+.038*s; A1=180+12*s; A2=310+9*s; E=200e9
    d_mm=P*((L1/(A1*1e-6))+(L2/(A2*1e-6)))/E*1000
    add(0,'Stepped bar · axial deformation',f'A two-segment steel bar carries {P/1000:.1f} kN. Segment 1: L={L1:.3f} m, A={A1} mm²; segment 2: L={L2:.3f} m, A={A2} mm². With E=200 GPa, find the total extension in mm.',d_mm,'mm',f'δ=ΣPL/(AE)=P/E×[L₁/A₁+L₂/A₂]. Substituting consistent SI areas gives δ={d_mm:.5f} mm.',k+1)
    P2=(95+7*s)*1000; Es=200000; Eb=105000; As=400+15*s; Ab=650+20*s
    sigs=P2*Es/(Es*As+Eb*Ab)
    add(0,'Composite bar · load sharing',f'A steel and brass bar are connected in parallel between rigid plates. Total tensile load={P2/1000:.1f} kN; Eₛ=200 GPa, Aₛ={As} mm²; Eᵦ=105 GPa, Aᵦ={Ab} mm². Find steel stress in MPa.',sigs,'MPa',f'Equal extension gives Pₛ/P=EₛAₛ/(EₛAₛ+EᵦAᵦ). Hence σₛ=Pₛ/Aₛ=P Eₛ/(EₛAₛ+EᵦAᵦ)={sigs:.4f} MPa.',10+k)
    power=18+2.2*s; rpm=720+45*s; dia=42+2*s; T=9550*power/rpm; tau=16*T*1000/(math.pi*dia**3)
    add(0,'Power shaft · torsional stress',f'A solid shaft transmits {power:.1f} kW at {rpm} rpm. Its diameter is {dia} mm. Determine maximum torsional shear stress in MPa.',tau,'MPa',f'T=9550P/N={T:.4f} N·m. For a solid shaft, τmax=16T/(πd³)={tau:.4f} MPa.',20+k)
    b=35+3*s; h=75+4*s; M=(1.8+.17*s)*1e6; I=b*h**3/12; sig=M*(h/2)/I
    add(0,'Beam section · extreme-fibre stress',f'A rectangular beam section has b={b} mm and h={h} mm. At a section, bending moment is {M/1e6:.2f} kN·m. Find the maximum bending stress in MPa.',sig,'MPa',f'I=bh³/12={I:.3e} mm⁴; σmax=Mc/I=M(h/2)/I={sig:.4f} MPa.',30+k)
    V=(48+5*s)*1000; b2=40+2*s; h2=90+3*s; tauv=1.5*V/(b2*h2)
    add(0,'Rectangular beam · maximum shear',f'A rectangular beam of width {b2} mm and depth {h2} mm carries a transverse shear force of {V/1000:.1f} kN. Determine maximum shear stress in MPa.',tauv,'MPa',f'For a rectangle, τmax=3V/(2A)=1.5V/(bh)={tauv:.4f} MPa.',40+k)
    L=(850+35*s); E2=200000; I2=(18+1.2*s)*1e6; F=(1.2+.12*s)*1000; w=1.5+.12*s
    delta=F*L**3/(3*E2*I2)+w*L**4/(8*E2*I2)
    add(0,'Cantilever · combined tip deflection',f'A cantilever of length {L} mm has E=200 GPa and I={I2/1e6:.2f}×10⁶ mm⁴. It carries a tip load {F/1000:.2f} kN and a full-length UDL {w:.2f} N/mm. Find free-end deflection in mm.',delta,'mm',f'δ=PL³/(3EI)+wL⁴/(8EI)={delta:.4f} mm. Both load contributions are added by superposition.',50+k)
    P3=(55+4*s)*1000; lengths=[.9+.04*s,1.1+.03*s,.65+.02*s]; areas=[220+5*s,300+7*s,180+4*s]; U=sum(P3**2*L/(2*(a*1e-6)*E) for L,a in zip(lengths,areas))
    add(0,'Stepped bar · strain energy',f'A three-segment steel bar carries {P3/1000:.1f} kN. Segment lengths are {lengths[0]:.2f}, {lengths[1]:.2f}, {lengths[2]:.2f} m and areas are {areas[0]}, {areas[1]}, {areas[2]} mm². E=200 GPa. Find total strain energy in joules.',U,'J',f'U=ΣP²L/(2AE). Evaluating the three segment contributions gives U={U:.3f} J.',60+k)
    sx=65+5*s; sy=-18-1.1*s; txy=28+2.3*s; p1=(sx+sy)/2+math.sqrt(((sx-sy)/2)**2+txy**2)
    add(0,'Plane stress · maximum principal stress',f'At a point, σx={sx:.1f} MPa, σy={sy:.1f} MPa and τxy={txy:.1f} MPa. Determine the maximum principal stress in MPa.',p1,'MPa',f'σ₁=(σx+σy)/2+√[((σx−σy)/2)²+τxy²]={p1:.4f} MPa.',70+k)
    E3=200000; I3=(6.5+.35*s)*1e6; L3=2400+90*s; K=.8+0.04*(s%4); Pcr=math.pi**2*E3*I3/(K*L3)**2/1000
    add(0,'Column · Euler buckling with end restraint',f'A column has E=200 GPa, I={I3/1e6:.2f}×10⁶ mm⁴, actual length {L3} mm and effective-length factor K={K:.2f}. Find Euler critical load in kN.',Pcr,'kN',f'Lₑ=KL={K*L3:.1f} mm. Pcr=π²EI/(KL)²={Pcr:.4f} kN.',80+k)
    pressure=2.4+.18*s; D=450+12*s; Su=410+8*s; FS=3.2; eta=.88; sigma_allow=Su/FS; t=pressure*D/(2*sigma_allow*eta)
    add(0,'Thin cylinder · pressure design',f'A thin cylindrical vessel has internal pressure {pressure:.2f} MPa and internal diameter {D} mm. Material ultimate tensile strength={Su} MPa, factor of safety=3.2 and joint efficiency=0.88. Find required wall thickness using hoop stress in mm.',t,'mm',f'σallow=Sut/FS={sigma_allow:.3f} MPa. From pD/(2tη)=σallow, t=pD/(2ησallow)={t:.4f} mm.',90+k)

    # 1 Engineering Mechanics
    L=8.0+.25*s; p1=(12+1.4*s); p2=18+1.1*s; x1=.22*L; x2=.71*L; w=2.0+.18*s
    RA=(p1*(L-x1)+p2*(L-x2)+w*L*(L/2))/L
    add(1,'Simply supported beam · reactions',f'A simply supported beam of span {L:.2f} m carries point loads {p1:.1f} kN at x={x1:.2f} m and {p2:.1f} kN at x={x2:.2f} m from the left support, plus UDL {w:.2f} kN/m over the full span. Find the left reaction in kN.',RA,'kN',f'Taking moments about the right support: R_A L=P₁(L−x₁)+P₂(L−x₂)+wL(L/2). Thus R_A={RA:.4f} kN.',k+101)
    W=(4.5+.35*s)*1000; theta=math.radians(18+2.2*s); mu=.22+.018*s; Fup=W*(math.sin(theta)+mu*math.cos(theta))/1000
    add(1,'Inclined plane · impending upward motion',f'A block weighing {W/1000:.2f} kN is pulled up a rough {math.degrees(theta):.1f}° incline. Coefficient of friction μ={mu:.3f}. Determine the force parallel to the plane required for impending upward motion in kN.',Fup,'kN',f'At impending upward motion, F=W sinθ+μW cosθ={Fup:.4f} kN.',k+111)
    Wt=(22+2.1*s); ang=math.radians(28+3*s); member=Wt/math.sin(ang)
    add(1,'Truss joint · diagonal member force',f'A pin joint is in equilibrium under a downward load of {Wt:.2f} kN and two two-force members: one horizontal and one inclined at {math.degrees(ang):.1f}° to the horizontal. Find the magnitude of force in the inclined member in kN.',member,'kN',f'Vertical equilibrium gives Fd sinθ=W, so Fd=W/sinθ={member:.4f} kN.',k+121)
    bf=180+8*s; hf=18+1.2*s; bw=24+1.0*s; hw=130+5*s; Af=bf*hf; Aw=bw*hw; ybar=(Af*hf/2+Aw*(hf+hw/2))/(Af+Aw)
    add(1,'T-section · centroid location',f'A T-section consists of a bottom flange {bf}×{hf} mm and a web {bw}×{hw} mm placed centrally on it. Find centroid height above the bottom in mm.',ybar,'mm',f'ȳ=[A_f(h_f/2)+A_w(h_f+h_w/2)]/(A_f+A_w)={ybar:.4f} mm.',k+131)
    Icent=bf*hf**3/12+Af*(hf/2-ybar)**2+bw*hw**3/12+Aw*(hf+hw/2-ybar)**2
    add(1,'T-section · second moment of area',f'For the T-section with flange {bf}×{hf} mm and web {bw}×{hw} mm on the flange, calculate Ixx about the centroidal horizontal axis in mm⁴.',Icent,'mm^4',f'Using parallel-axis theorem: Ixx=bf hf³/12+A_f d_f²+bw hw³/12+A_w d_w²={Icent:.4e} mm⁴.',k+141)
    theta2=math.radians(12+2.5*s); aroll=(2/3)*G*math.sin(theta2)
    add(1,'Rolling cylinder · acceleration',f'A solid cylinder rolls without slipping down a {math.degrees(theta2):.1f}° incline. Determine its centre-of-mass acceleration in m/s².',aroll,'m/s^2',f'a=g sinθ/[1+I/(mR²)]. For a solid cylinder I/(mR²)=1/2, so a=(2/3)g sinθ={aroll:.4f} m/s².',k+151)
    m=18+1.7*s; kh=18e3+1.6e3*s; drop=.32+.025*s; comp=(m*G+math.sqrt((m*G)**2+2*kh*m*G*drop))/kh*1000
    add(1,'Spring impact · maximum compression',f'A {m:.2f} kg block is released from rest {drop:.3f} m above an initially uncompressed vertical spring of stiffness {kh/1000:.2f} kN/m. Neglect losses. Find maximum spring compression in mm.',comp,'mm',f'At maximum compression, mg(h+x)=½kx². Solving gives x=[mg+√((mg)²+2k mgh)]/k. Here x={comp:.4f} mm.',k+161)
    m1=8+1.1*s; m2=12+.9*s; u1=7+.4*s; u2=-1-.1*s; e=.55+.025*s; v2=(m1*(1+e)*u1+(m2-e*m1)*u2)/(m1+m2)
    add(1,'Impact · coefficient of restitution',f'In a direct impact, m₁={m1:.2f} kg with u₁={u1:.2f} m/s collides with m₂={m2:.2f} kg moving at u₂={u2:.2f} m/s in the same positive axis. Coefficient of restitution e={e:.3f}. Find final velocity of body 2 in m/s.',v2,'m/s',f'Using momentum conservation and v₂−v₁=e(u₁−u₂), v₂=[m₁(1+e)u₁+(m₂−em₁)u₂]/(m₁+m₂)={v2:.4f} m/s.',k+171)
    I=2.2+.24*s; T=35+4*s; t=.8+.07*s; rpm0=450+25*s; w0=rpm0*2*math.pi/60; rpmf=(w0+T/I*t)*60/(2*math.pi)
    add(1,'Rotational dynamics · final speed',f'A flywheel with moment of inertia {I:.2f} kg·m² is acted on by constant net torque {T:.1f} N·m for {t:.2f} s. Initial speed is {rpm0} rpm. Find final speed in rpm.',rpmf,'rpm',f'α=T/I={T/I:.4f} rad/s²; ω₂=ω₁+αt. Converting back to rpm gives {rpmf:.3f} rpm.',k+181)
    u=26+1.2*s; angle=math.radians(30+3*s); H=7+.8*s; tf=(u*math.sin(angle)+math.sqrt((u*math.sin(angle))**2+2*G*H))/G; rng=u*math.cos(angle)*tf
    add(1,'Projectile · range from elevated launch',f'A projectile is fired at {u:.2f} m/s at {math.degrees(angle):.1f}° above horizontal from a point {H:.2f} m above the landing plane. Neglect air resistance. Find horizontal range in metres.',rng,'m',f' t=[u sinθ+√(u²sin²θ+2gH)]/g={tf:.4f} s. Range=u cosθ·t={rng:.4f} m.',k+191)

    # 2 Fluid Mechanics
    Dm=.09+.004*s; Lm=55+4*s; f=.021+.0008*s; Ksum=2.8+.25*s; head=14+1.1*s; area=math.pi*Dm**2/4; V=math.sqrt(2*G*head/(f*Lm/Dm+Ksum)); Q=area*V*1000
    add(2,'Pipe flow · Darcy and minor losses',f'Water flows through a {Dm*1000:.0f} mm pipe of length {Lm:.1f} m. Darcy friction factor={f:.4f}; sum of minor-loss coefficients={Ksum:.2f}; available head={head:.2f} m. Find discharge in L/s.',Q,'L/s',f'hL=[fL/D+ΣK]V²/(2g). Thus V=√[2ghL/(fL/D+ΣK)]={V:.4f} m/s and Q=AV={Q:.4f} L/s.',k+201)
    rho=998; Qb=.045+.004*s; Db=.14+.006*s; vb=4*Qb/(math.pi*Db**2); Fb=2*rho*Qb*vb
    add(2,'Momentum · 180-degree pipe bend',f'Water (ρ=998 kg/m³) flows through a horizontal 180° return bend. Discharge={Qb:.3f} m³/s and uniform pipe diameter={Db*1000:.0f} mm. Both ends are at atmospheric pressure and elevation changes are negligible. Find the magnitude of the fluid force on the bend in kN.',Fb/1000,'kN',f'V=Q/A={vb:.4f} m/s. Momentum change magnitude for a 180° turn is 2ρQV; F={Fb/1000:.4f} kN.',k+211)
    d1=.18+.005*s; d2=.075+.003*s; Cd=.97; hm=.42+.025*s; A1=math.pi*d1**2/4; A2=math.pi*d2**2/4; qv=Cd*A2*math.sqrt(2*G*hm/(1-(A2/A1)**2))*1000
    add(2,'Venturimeter · discharge',f'A horizontal venturimeter carries water. Inlet diameter={d1*1000:.0f} mm, throat diameter={d2*1000:.0f} mm, differential pressure head={hm:.3f} m of water and Cd={Cd:.2f}. Find actual discharge in L/s.',qv,'L/s',f'Q=Cd A₂√[2gh/(1−β⁴)], β=A₂/A₁. Substitution gives Q={qv:.4f} L/s.',k+221)
    Dp=.012+.0005*s; dp=75e3+5e3*s; mu=.001+.00003*s; Lp=12+1.1*s; Qp=math.pi*Dp**4*dp/(128*mu*Lp)*1000
    add(2,'Laminar flow · Hagen–Poiseuille',f'Oil of viscosity {mu:.5f} Pa·s flows laminarly through a {Dp*1000:.1f} mm diameter, {Lp:.1f} m long tube. Pressure drop is {dp/1000:.1f} kPa. Find discharge in L/s.',Qp,'L/s',f'Q=πD⁴Δp/(128μL)={Qp:.5f} L/s.',k+231)
    U=2.5+.18*s; B=.7+.04*s; Lp2=1.5+.08*s; nu=1.5e-5; Rex=U*Lp2/nu; Cf=1.328/math.sqrt(Rex); Drag=Cf*.5*1.2*U**2*B*Lp2
    add(2,'Boundary layer · laminar plate drag',f'Air at ρ=1.2 kg/m³ and ν=1.5×10⁻⁵ m²/s flows at {U:.2f} m/s over one side of a smooth flat plate {Lp2:.2f} m long and {B:.2f} m wide. Assuming laminar flow, estimate total skin-friction drag in N.',Drag,'N',f'ReL=UL/ν={Rex:.3e}; average Cf=1.328/√ReL={Cf:.5f}. Drag=Cf(½ρU²)(BL)={Drag:.4f} N.',k+241)
    depth=2.2+.17*s; width=1.5+.08*s; height=2.8+.12*s; hc=depth+height/2; Fhyd=1000*G*hc*width*height/1000
    add(2,'Hydrostatics · force on vertical gate',f'A vertical rectangular gate is {width:.2f} m wide and {height:.2f} m high. Its top edge is {depth:.2f} m below the water surface. Find the resultant hydrostatic force in kN.',Fhyd,'kN',f'Area=bh={width*height:.4f} m²; centroid depth hc=top depth+h/2={hc:.4f} m. F=ρg hc A={Fhyd:.4f} kN.',k+251)
    Qpump=.035+.003*s; Hpump=28+2*s; etap=.72+.012*s; Ppump=1000*G*Qpump*Hpump/etap/1000
    add(2,'Pump · shaft power',f'A pump delivers water at {Qpump:.3f} m³/s against a total head of {Hpump:.1f} m. Overall efficiency={etap:.3f}. Find required shaft power in kW.',Ppump,'kW',f'Pshaft=ρgQH/η={Ppump:.4f} kW.',k+261)
    hliq=1.2+.12*s; Hfall=3.5+.25*s; xrange=2*math.sqrt(hliq*Hfall)
    add(2,'Tank orifice · horizontal jet range',f'A small orifice is located {hliq:.2f} m below the free surface of a large tank and {Hfall:.2f} m above the ground. Neglect losses. Find the horizontal distance from the tank wall where the jet strikes the ground in metres.',xrange,'m',f'Exit speed V=√(2gh); fall time t=√(2H/g). Thus x=Vt=2√(hH)={xrange:.4f} m.',k+271)
    Re=1.2e5+1.1e4*s; fD=.3164/(Re**.25); Df=.055+.002*s; Lf=35+3*s; Vf=1.6+.1*s; hL=fD*Lf/Df*Vf**2/(2*G)
    add(2,'Turbulent pipe · Blasius friction loss',f'For a smooth pipe, Reynolds number={Re:.0f}, diameter={Df*1000:.1f} mm, length={Lf:.1f} m and mean velocity={Vf:.2f} m/s. Use Blasius f=0.3164/Re^0.25. Find Darcy head loss in metres.',hL,'m',f'fD=0.3164/Re^0.25={fD:.5f}; hL=fD(L/D)V²/(2g)={hL:.4f} m.',k+281)
    hcent=3.0+.22*s; hrect=1.4+.06*s; hcp=hcent+hrect**2/(12*hcent)
    add(2,'Hydrostatics · centre of pressure',f'A vertical rectangular plate has height {hrect:.2f} m, with its centroid {hcent:.2f} m below the free surface. Find the depth of centre of pressure in metres.',hcp,'m',f'hcp=hc+IG/(hc A)=hc+h²/(12hc)={hcp:.4f} m.',k+291)

    # 3 Thermodynamics
    r=7.5+.35*s; gamma=1.4; etaotto=1-1/(r**(gamma-1))
    add(3,'Otto cycle · air-standard efficiency',f'An ideal air-standard Otto cycle has compression ratio r={r:.2f}. Take γ=1.4. Find thermal efficiency in percent.',etaotto*100,'% ',f'ηotto=1−1/r^(γ−1)=1−1/{r:.2f}^0.4={etaotto*100:.4f}%.',k+301)
    rc=1.7+.07*s; rd=13+.45*s; etad=1-(1/(rd**(gamma-1)))*((rc**gamma-1)/(gamma*(rc-1)))
    add(3,'Diesel cycle · air-standard efficiency',f'An ideal Diesel cycle has compression ratio r={rd:.2f} and cut-off ratio ρ={rc:.2f}. Take γ=1.4. Find thermal efficiency in percent.',etad*100,'% ',f'ηDiesel=1−[1/r^(γ−1)]·[(ρ^γ−1)/(γ(ρ−1))]={etad*100:.4f}%.',k+311)
    rp=7+0.65*s; etab=1-rp**(-(gamma-1)/gamma)
    add(3,'Brayton cycle · thermal efficiency',f'An ideal simple Brayton cycle operates with pressure ratio rp={rp:.2f}. For air, γ=1.4. Determine cycle thermal efficiency in percent.',etab*100,'% ',f'η=1−1/rp^[(γ−1)/γ]={etab*100:.4f}%.',k+321)
    h1=191+4*s; h2=h1+9+0.7*s; h3=3300+22*s; h4=2250+28*s; etaR=((h3-h4)-(h2-h1))/(h3-h2)*100
    add(3,'Rankine cycle · thermal efficiency',f'A simple Rankine cycle has h₁={h1} kJ/kg at pump inlet, h₂={h2:.1f} kJ/kg at boiler inlet, h₃={h3} kJ/kg at turbine inlet and h₄={h4} kJ/kg at turbine exit. Find thermal efficiency in percent.',etaR,'% ',f'η=[(h₃−h₄)−(h₂−h₁)]/(h₃−h₂)×100={etaR:.4f}%.',k+331)
    dh=95+5.5*s; vexit=math.sqrt(2*dh*1000)
    add(3,'Steam nozzle · exit velocity',f'Steam enters an adiabatic nozzle at negligible velocity. The enthalpy drop is {dh:.1f} kJ/kg. Neglect heat transfer and potential energy change. Find exit velocity in m/s.',vexit,'m/s',f'Ve²/2=Δh×1000; Ve=√(2×{dh:.1f}×1000)={vexit:.3f} m/s.',k+341)
    n=1.28+.012*s; R=.287; T1=300+3*s; pr=5.5+.35*s; wc=n/(n-1)*R*T1*(pr**((n-1)/n)-1)
    add(3,'Polytropic compressor · work input',f'Air is compressed polytropically from {1.0:.1f} bar to a pressure ratio of {pr:.2f}. Inlet temperature={T1} K; n={n:.3f}; R=0.287 kJ/(kg·K). Find compressor work input in kJ/kg.',wc,'kJ/kg',f'w=n/(n−1)RT₁[(p₂/p₁)^((n−1)/n)−1]={wc:.4f} kJ/kg.',k+351)
    cp=1.005; Rair=.287; Ta=300+4*s; Tb=500+8*s; p1=1.0; p2=1.5+.12*s; ds=cp*math.log(Tb/Ta)-Rair*math.log(p2/p1)
    add(3,'Ideal gas · entropy change',f'Air changes from T₁={Ta} K, p₁=1.0 bar to T₂={Tb} K, p₂={p2:.2f} bar. Take cp=1.005 and R=0.287 kJ/(kg·K). Find Δs in kJ/(kg·K).',ds,'kJ/(kg K)',f'Δs=cp ln(T₂/T₁)−R ln(p₂/p₁)={ds:.5f} kJ/(kg·K).',k+361)
    n2=1.3; T=300+3*s; rp2=12+0.6*s; stage=math.sqrt(rp2); w2=2*n2/(n2-1)*.287*T*(stage**((n2-1)/n2)-1)
    add(3,'Two-stage compressor · perfect intercooling',f'Air is compressed in two equal-ratio stages from 1 bar to {rp2:.2f} bar with perfect intercooling back to {T} K. Polytropic index n=1.30 and R=0.287 kJ/(kg·K). Find total work input in kJ/kg.',w2,'kJ/kg',f'Optimum intermediate pressure is √(p₁p₃), so each stage ratio=√{rp2:.2f}={stage:.4f}. Total work=2[n/(n−1)]RT₁[rstage^((n−1)/n)−1]={w2:.4f} kJ/kg.',k+371)
    TL=260+2*s; TH=305+2.5*s; cop=TL/(TH-TL)
    add(3,'Carnot refrigerator · COP',f'A reversible refrigerator operates between {TL} K and {TH:.1f} K. Find its maximum coefficient of performance.',cop,'',f'COPR=TL/(TH−TL)={TL}/({TH:.1f}−{TL})={cop:.4f}.',k+381)
    hf=640+8*s; hfg=2050+12*s; h=hf+(0.72+.012*s)*hfg; x=(h-hf)/hfg
    add(3,'Wet steam · quality from enthalpy',f'Wet steam at a given pressure has hf={hf} kJ/kg and hfg={hfg} kJ/kg. Its specific enthalpy is {h:.2f} kJ/kg. Determine dryness fraction.',x,'',f'x=(h−hf)/hfg=({h:.2f}−{hf})/{hfg}={x:.5f}.',k+391)

    # 4 Heat Transfer
    Ai=2.0+.12*s; L1=.08+.004*s; k1=45; L2=.055+.003*s; k2=1.2+.06*s; hi=35+1.5*s; ho=12+.5*s; Ti=500+5*s; To=300+2*s
    Rth=1/(hi*Ai)+L1/(k1*Ai)+L2/(k2*Ai)+1/(ho*Ai); qwall=(Ti-To)/Rth
    add(4,'Composite wall · convection and conduction',f'A composite wall of area {Ai:.2f} m² has layers L₁={L1:.3f} m, k₁=45 W/mK and L₂={L2:.3f} m, k₂={k2:.2f} W/mK. Inside/outside convection coefficients are {hi:.1f}/{ho:.1f} W/m²K and fluid temperatures are {Ti} / {To} K. Find steady heat loss in W.',qwall,'W',f'Rtotal=1/(hiA)+L₁/(k₁A)+L₂/(k₂A)+1/(hoA)={Rth:.6f} K/W. Q=(Ti−To)/Rtotal={qwall:.3f} W.',k+401)
    wfin=.025+.001*s; tfin=.0025; hfin=35+2*s; kfin=180; Lfin=.06+.004*s; Ac=wfin*tfin; Pfin=2*(wfin+tfin); mfin=math.sqrt(hfin*Pfin/(kfin*Ac)); theta=80+3*s; qfin=math.sqrt(hfin*Pfin*kfin*Ac)*theta*math.tanh(mfin*Lfin)
    add(4,'Straight fin · heat dissipation',f'A straight rectangular fin has width {wfin*1000:.1f} mm, thickness {tfin*1000:.1f} mm and length {Lfin*1000:.1f} mm. k=180 W/mK, h={hfin:.1f} W/m²K and base excess temperature={theta:.1f} K. Assume an insulated tip. Find heat transfer per fin in W.',qfin,'W',f'm=√(hP/kAc)={mfin:.3f} m⁻¹. qf=√(hPkAc)θb tanh(mL)={qfin:.4f} W.',k+411)
    e1=.8+.01*s; e2=.72+.012*s; T1=850+12*s; T2=500+8*s; qrad=SIGMA*(T1**4-T2**4)/(1/e1+1/e2-1)
    add(4,'Radiation · two large gray plates',f'Two large parallel gray plates at {T1} K and {T2} K have emissivities ε₁={e1:.3f} and ε₂={e2:.3f}. Find net radiative heat flux in W/m².',qrad,'W/m^2',f'q″=σ(T₁⁴−T₂⁴)/(1/ε₁+1/ε₂−1)={qrad:.3f} W/m².',k+421)
    rhoS=7800; cS=460; V=.0012+.00008*s; Asurf=.12+.006*s; hs=45+2*s; Ti=450+5*s; Tinf=300; target=380+2*s; tm=-(rhoS*V*cS/(hs*Asurf))*math.log((target-Tinf)/(Ti-Tinf))
    add(4,'Transient conduction · lumped cooling time',f'A small steel component (ρ=7800 kg/m³, cp=460 J/kgK) has volume {V:.5f} m³ and exposed area {Asurf:.3f} m². It cools from {Ti} K in air at 300 K with h={hs:.1f} W/m²K. Assuming lumped capacitance, find time to reach {target} K in seconds.',tm,'s',f'T(t)−T∞=(Ti−T∞)exp[−hAt/(ρVc)]. Solving t=−ρVc/(hA) ln[(T−T∞)/(Ti−T∞)]={tm:.3f} s.',k+431)
    U=280+12*s; DT1=95+3*s; DT2=48+2*s; LMTD=(DT1-DT2)/math.log(DT1/DT2); UA=1.4+.12*s; qhx=U*UA*LMTD
    add(4,'Heat exchanger · LMTD method',f'A counterflow heat exchanger has overall heat-transfer coefficient U={U:.1f} W/m²K, area A={UA:.2f} m² and terminal temperature differences ΔT₁={DT1:.1f} K and ΔT₂={DT2:.1f} K. Find heat-transfer rate in kW.',qhx/1000,'kW',f'ΔTlm=(ΔT₁−ΔT₂)/ln(ΔT₁/ΔT₂)={LMTD:.4f} K. Q=UAΔTlm={qhx/1000:.4f} kW.',k+441)
    kins=.055+.002*s; hcrit=9+0.4*s; rcrit=kins/hcrit*1000
    add(4,'Insulation · critical radius of cylinder',f'A cylindrical insulation material has thermal conductivity k={kins:.3f} W/mK and external convection coefficient h={hcrit:.2f} W/m²K. Find critical radius in mm.',rcrit,'mm',f'rcrit=k/h={kins:.3f}/{hcrit:.2f}={rcrit:.4f} mm.',k+451)
    ks=16+.5*s; r1=.015+.001*s; r2=.055+.002*s; Th=450+5*s; Tc=310+2*s; qs=4*math.pi*ks*(Th-Tc)/(1/r1-1/r2)
    add(4,'Sphere · radial steady conduction',f'A hollow spherical shell has inner radius {r1*1000:.1f} mm, outer radius {r2*1000:.1f} mm and k={ks:.2f} W/mK. Inner and outer surface temperatures are {Th} K and {Tc} K. Find heat-transfer rate in W.',qs,'W',f'Q=4πk(T₁−T₂)/(1/r₁−1/r₂)={qs:.4f} W.',k+461)
    Reh=2e4+1500*s; Pr=.70+.015*s; kair=.026+.0004*s; Dh=.018+.001*s; Nu=.023*Reh**.8*Pr**.4; hconv=Nu*kair/Dh; Aconv=.35+.025*s; dT=42+2*s; qconv=hconv*Aconv*dT
    add(4,'Internal flow · Dittus–Boelter correlation',f'Air flows inside a tube with Re={Reh:.0f}, Pr={Pr:.3f}, k={kair:.4f} W/mK and diameter {Dh*1000:.1f} mm. Use Nu=0.023 Re^0.8 Pr^0.4. For area {Aconv:.3f} m² and wall-to-bulk temperature difference {dT:.1f} K, find heat-transfer rate in W.',qconv,'W',f'Nu={Nu:.3f}; h=Nu k/D={hconv:.3f} W/m²K. Q=hAΔT={qconv:.3f} W.',k+471)
    Cmin=1.8+.12*s; Cr=.42+.018*s; NTU=.8+.07*s; eps=(1-math.exp(-NTU*(1-Cr)))/(1-Cr*math.exp(-NTU*(1-Cr))); Thot=150+4*s; Tcold=25+1.2*s; qntu=eps*Cmin*(Thot-Tcold)
    add(4,'Heat exchanger · effectiveness–NTU',f'A counterflow heat exchanger has Cmin={Cmin:.2f} kW/K, capacity-rate ratio Cr={Cr:.3f}, and NTU={NTU:.2f}. Inlet temperatures are {Thot}°C and {Tcold:.1f}°C. Find heat-transfer rate in kW.',qntu,'kW',f'ε=[1−exp(−NTU(1−Cr))]/[1−Cr exp(−NTU(1−Cr))]={eps:.5f}. Q=ε Cmin(Thi−Tci)={qntu:.4f} kW.',k+481)
    Ts=650+8*s; Tsur=300+3*s; Tinf=300; emiss=.72+.015*s; hmix=18+1.1*s; Aarea=.6+.04*s; qtotal=Aarea*(hmix*(Ts-Tinf)+emiss*SIGMA*(Ts**4-Tsur**4))
    add(4,'Combined modes · convection and radiation',f'A surface of area {Aarea:.2f} m² is at {Ts} K, exposed to surroundings at {Tsur} K and fluid at 300 K. ε={emiss:.3f}, h={hmix:.1f} W/m²K. Find total heat loss in kW.',qtotal/1000,'kW',f'Q=A[h(Ts−T∞)+εσ(Ts⁴−Tsur⁴)]={qtotal/1000:.4f} kW.',k+491)

    # 5 Theory of Machines
    z1=18+2*s; z2=54+3*s; z3=24+2*s; z4=72+4*s; nin=900+35*s; nout=nin*z1/z2*z3/z4
    add(5,'Compound gear train · output speed',f'A compound spur-gear train has gears with teeth z₁={z1}, z₂={z2}, z₃={z3}, z₄={z4}; gears 2 and 3 are on the same shaft. Gear 1 rotates at {nin} rpm and drives gear 2; gear 3 drives gear 4. Find output speed in rpm.',nout,'rpm',f'Nout=Nin(z₁/z₂)(z₃/z₄)={nout:.4f} rpm.',k+501)
    zs=20+2*s; zr=80+3*s; ns=1200+40*s; nc=ns/(1+zr/zs)
    add(5,'Epicyclic gear train · fixed ring',f'In a simple planetary gear set, the ring gear is fixed. Sun gear has {zs} teeth and rotates at {ns} rpm. Ring gear has {zr} teeth. Find carrier speed in rpm.',nc,'rpm',f'With ring fixed, Nc=Ns·Zs/(Zs+Zr)={nc:.4f} rpm.',k+511)
    DE=850+35*s; omega=2*math.pi*(450+25*s)/60; Cs=.018+.001*s; Ifly=DE/(omega**2*Cs)
    add(5,'Flywheel · required moment of inertia',f'A flywheel must absorb an energy fluctuation of {DE} J at mean speed {450+25*s} rpm. Coefficient of fluctuation of speed Cs={Cs:.3f}. Find required moment of inertia in kg·m².',Ifly,'kg m^2',f'ΔE=Iω²Cs; ω={omega:.4f} rad/s. I=ΔE/(ω²Cs)={Ifly:.4f} kg·m².',k+521)
    hgov=.18+.012*s; Ngov=60/(2*math.pi)*math.sqrt(G/hgov)
    add(5,'Watt governor · equilibrium speed',f'A Watt governor has ball-arm geometry such that governor height h={hgov:.3f} m. Using ω²=g/h, find equilibrium speed in rpm.',Ngov,'rpm',f'ω=√(g/h)={math.sqrt(G/hgov):.4f} rad/s; N=60ω/(2π)={Ngov:.3f} rpm.',k+531)
    U1=(.8+.08*s)*(.12+.008*s); U2=(1.1+.05*s)*(.10+.006*s); ang=math.radians(35+5*s); Ur=math.sqrt(U1**2+U2**2+2*U1*U2*math.cos(ang)); rb=.075+.004*s; mb=Ur/rb
    add(5,'Rotating masses · balancing mass',f'Two rotating masses produce unbalances U₁={U1:.4f} kg·m and U₂={U2:.4f} kg·m at an angular separation of {math.degrees(ang):.1f}°. Find the balancing mass in kg at radius {rb*1000:.1f} mm.',mb,'kg',f'Resultant unbalance=√(U₁²+U₂²+2U₁U₂cosθ)={Ur:.5f} kg·m. mb=Ur/rb={mb:.4f} kg.',k+541)
    Ig=1.8+.15*s; rpmg=900+45*s; Om=.35+.03*s; Cg=Ig*(rpmg*2*math.pi/60)*Om
    add(5,'Gyroscope · gyroscopic couple',f'A rotor has mass moment of inertia {Ig:.2f} kg·m² and spins at {rpmg} rpm. Its axis precesses at {Om:.3f} rad/s. Find gyroscopic couple in N·m.',Cg,'N m',f'C=IωΩ; ω={rpmg}×2π/60 rad/s. C={Cg:.4f} N·m.',k+551)
    mosc=18+1.5*s; kosc=24e3+1.5e3*s; zeta=.04+.008*s; fd=math.sqrt(kosc/mosc)*math.sqrt(1-zeta**2)/(2*math.pi)
    add(5,'Damped vibration · natural frequency',f'A single-degree-of-freedom system has mass {mosc:.2f} kg, stiffness {kosc/1000:.2f} kN/m and damping ratio ζ={zeta:.3f}. Find damped natural frequency in Hz.',fd,'Hz',f'ωd=√(k/m)√(1−ζ²); fd=ωd/(2π)={fd:.4f} Hz.',k+561)
    muB=.28+.012*s; wrap=math.radians(160+5*s); Tslack=220+15*s; Ttight=Tslack*math.exp(muB*wrap)
    add(5,'Belt drive · tension ratio',f'A flat belt wraps a pulley through {math.degrees(wrap):.1f}°. Coefficient of friction μ={muB:.3f}; slack-side tension={Tslack} N. Find tight-side tension in N at impending slip.',Ttight,'N',f'T₁/T₂=e^(μθ); T₁={Tslack}e^({muB:.3f}×{wrap:.4f})={Ttight:.4f} N.',k+571)
    rise=.035+.003*s; beta=math.radians(30+2*s); omegaC=18+1.1*s; amax=(math.pi**2/2)*rise*omegaC**2/(beta**2)
    add(5,'SHM cam · maximum follower acceleration',f'A cam gives a simple-harmonic rise of {rise*1000:.1f} mm over {math.degrees(beta):.1f}° of cam rotation. Cam angular speed={omegaC:.2f} rad/s. Find maximum follower acceleration in m/s².',amax,'m/s^2',f'a_max=(π²/2)hω²/β² for SHM rise, with β in radians. Substitution gives {amax:.4f} m/s².',k+581)
    delt=.00035+.000035*s; Ncrit=60/(2*math.pi)*math.sqrt(G/delt)
    add(5,'Shaft · critical speed from static deflection',f'The static deflection of a rotating shaft under its rotor weight is {delt*1000:.3f} mm. Using the simple Jeffcott approximation, find critical speed in rpm.',Ncrit,'rpm',f'ωc=√(g/δ); Nc=60ωc/(2π)={Ncrit:.3f} rpm.',k+591)

    # 6 Machine Design
    Mb=(1.2+.12*s)*1e6; Tb=(.85+.1*s)*1e6; tauallow=55+2*s; Te=math.sqrt(Mb**2+Tb**2); dshaft=(16*Te/(math.pi*tauallow))**(1/3)
    add(6,'Shaft design · combined bending and torsion',f'A solid shaft transmits bending moment {Mb/1e6:.2f} kN·m and torque {Tb/1e6:.2f} kN·m. Allowable maximum shear stress={tauallow} MPa. Using maximum shear stress theory, find required diameter in mm.',dshaft,'mm',f'Te=√(M²+T²)={Te/1e6:.4f} kN·m. d=[16Te/(πτallow)]^(1/3)={dshaft:.4f} mm.',k+601)
    Wsp=7.5+.55*s; Dsp=90+4*s; dsp=12+0.5*s; C=Dsp/dsp; Kw=(4*C-1)/(4*C-4)+.615/C; taus=Kw*8*Wsp*1000*Dsp/(math.pi*dsp**3)
    add(6,'Helical spring · Wahl-corrected shear stress',f'A close-coiled helical spring carries {Wsp:.2f} kN. Mean coil diameter={Dsp} mm and wire diameter={dsp:.1f} mm. Find maximum shear stress using Wahl factor in MPa.',taus,'MPa',f'C=D/d={C:.4f}; Kw=(4C−1)/(4C−4)+0.615/C={Kw:.4f}. τ=Kw·8WD/(πd³)={taus:.4f} MPa.',k+611)
    Fi=22+2*s; Pext=65+5*s; Cb=.22+.025*(s%5); At=245+8*s; nbolts=4; sigb=(Fi*1000+Cb*Pext*1000/nbolts)/At
    add(6,'Bolted joint · bolt tensile stress',f'A preloaded joint has {nbolts} identical bolts. Initial preload per bolt={Fi:.1f} kN. External separating load={Pext:.1f} kN is shared equally; joint constant C={Cb:.3f}. Tensile-stress area per bolt={At} mm². Find maximum bolt stress in MPa.',sigb,'MPa',f'Bolt load=Fi+C(Pext/n)={Fi:.2f}+{Cb:.3f}×({Pext:.1f}/4) kN. Divide by At to obtain σb={sigb:.4f} MPa.',k+621)
    sigbend=95+4*s; bgear=35+2*s; mod=4+0.2*s; Y=.30+.006*s; Wt=sigbend*bgear*mod*Y
    add(6,'Spur gear · Lewis bending capacity',f'A spur gear has allowable bending stress {sigbend:.1f} MPa, face width {bgear} mm, module {mod:.2f} mm and Lewis form factor Y={Y:.3f}. Using Lewis equation, find allowable tangential tooth load in N.',Wt,'N',f'Wt=σb b m Y={sigbend:.1f}×{bgear}×{mod:.2f}×{Y:.3f}={Wt:.3f} N.',k+631)
    Cb=28+2.2*s; Pbr=8.5+.35*s; nlife=720+35*s; life=(Cb/Pbr)**3*1e6/(60*nlife)
    add(6,'Rolling bearing · L10 life',f'A ball bearing has dynamic capacity C={Cb:.2f} kN and equivalent dynamic load P={Pbr:.2f} kN. Shaft speed={nlife} rpm. Find basic rating life L10 in operating hours.',life,'h',f'L10=(C/P)³ million revolutions. Life in hours=(C/P)³×10⁶/(60N)={life:.2f} h.',k+641)
    Sut=650+10*s; Se=260+8*s; siga=105+5*s; sigm=135+6*s; nf=1/(siga/Se+sigm/Sut)
    add(6,'Fatigue · modified Goodman factor of safety',f'A component has alternating stress {siga:.1f} MPa and mean stress {sigm:.1f} MPa. Endurance limit Se={Se:.1f} MPa and ultimate strength Sut={Sut:.1f} MPa. Find Goodman factor of safety.',nf,'',f'1/n=σa/Se+σm/Sut={siga:.1f}/{Se:.1f}+{sigm:.1f}/{Sut:.1f}; n={nf:.4f}.',k+651)
    nr=4; dr=18+1.2*s; tauR=85+3*s; Fshear=nr*math.pi*dr**2/2*tauR/1000
    add(6,'Riveted joint · double-shear capacity',f'A joint uses {nr} rivets of diameter {dr:.1f} mm, each in double shear. Allowable shear stress={tauR:.1f} MPa. Neglect bearing failure. Find total shear load capacity in kN.',Fshear,'kN',f'P=n×2×(πd²/4)τ=nπd²τ/2={Fshear:.4f} kN.',k+661)
    welds=2; throat=.707*(6+0.3*s); lw=70+4*s; tw=105+4*s; Fw=welds*throat*lw*tw/1000
    add(6,'Fillet weld · load capacity',f'Two longitudinal fillet welds, each of length {lw:.1f} mm and leg size {6+0.3*s:.1f} mm, carry a load. Allowable shear stress on throat={tw:.1f} MPa. Find total allowable load in kN.',Fw,'kN',f'Throat thickness=0.707s={throat:.3f} mm. P=2×throat×L×τallow={Fw:.4f} kN.',k+671)
    Tkey=(.55+.06*s)*1e6; dkey=45+2*s; bkey=14+0.5*s; hkey=9+0.4*s; taukey=60+2*s; sigck=120+4*s; ls=2*Tkey/(dkey*bkey*taukey); lc=4*Tkey/(dkey*hkey*sigck); lreq=max(ls,lc)
    add(6,'Shaft key · required length',f'A rectangular sunk key transmits torque {Tkey/1e6:.2f} kN·m on a {dkey} mm shaft. Key dimensions b={bkey:.1f} mm, h={hkey:.1f} mm; allowable shear stress={taukey:.1f} MPa and crushing stress={sigck:.1f} MPa. Find minimum key length in mm.',lreq,'mm',f'From shear, Ls=2T/(dbτ)={ls:.3f} mm. From crushing, Lc=4T/(dhσc)={lc:.3f} mm. Required length=max(Ls,Lc)={lreq:.3f} mm.',k+681)
    Wscr=32+2.5*s; dm=36+1.5*s; lead=6+0.35*s; mus=.12+.008*s; phi=math.atan(mus); lam=math.atan(lead/(math.pi*dm)); Ts=Wscr*1000*dm/2*math.tan(phi+lam)/1000
    add(6,'Power screw · raising torque',f'A square-thread power screw raises an axial load of {Wscr:.2f} kN. Mean diameter={dm:.1f} mm, lead={lead:.2f} mm and thread friction coefficient μ={mus:.3f}. Neglect collar friction. Find raising torque in N·m.',Ts,'N m',f'tanφ=μ; tanλ=lead/(πdm). T=Wdm/2 tan(φ+λ)={Ts:.4f} N·m.',k+691)

    # 7 Manufacturing
    Vcut=110+5*s; Ctool=420+15*s; ntool=.24+.008*s; Ttool=(Ctool/Vcut)**(1/ntool)
    add(7,'Tool life · Taylor equation',f'A cutting tool follows Taylor equation VTⁿ=C. At cutting speed V={Vcut} m/min, constant C={Ctool:.1f} and exponent n={ntool:.3f}. Find tool life in minutes.',Ttool,'min',f'T=C/V^(1/n)=({Ctool:.1f}/{Vcut})^(1/{ntool:.3f})={Ttool:.3f} min. (Use the numerical C and n supplied.)',k+701)
    Dturn=80+3*s; Lturn=240+12*s; Vturn=95+4*s; fturn=.22+.012*s; passes=2+(s%3); rpmturn=1000*Vturn/(math.pi*Dturn); tturn=passes*Lturn/(fturn*rpmturn)
    add(7,'Turning · machining time',f'A cylindrical job of diameter {Dturn} mm and cutting length {Lturn} mm is turned at V={Vturn:.1f} m/min and feed={fturn:.3f} mm/rev. Number of passes={passes}. Neglect approach and overtravel. Find total cutting time in minutes.',tturn,'min',f'N=1000V/(πD)={rpmturn:.3f} rpm. tm=iL/(fN)={tturn:.4f} min.',k+711)
    Ddr=24+1.2*s; Ldr=65+4*s; Vdr=22+1.5*s; fdr=.18+.012*s; rpmD=1000*Vdr/(math.pi*Ddr); td=(Ldr+.3*Ddr)/(fdr*rpmD)
    add(7,'Drilling · approach allowance and time',f'A through hole of diameter {Ddr:.1f} mm is drilled through a plate {Ldr:.1f} mm thick. Cutting speed={Vdr:.1f} m/min, feed={fdr:.3f} mm/rev and approach allowance=0.3D. Find drilling time in minutes.',td,'min',f'N=1000V/(πD)={rpmD:.3f} rpm; travel=L+0.3D. Time=(L+0.3D)/(fN)={td:.4f} min.',k+721)
    Ccast=3.5+.15*s; M1=.018+.001*s; M2=.025+.0012*s; ncast=2; tratio=Ccast*M2**ncast/(Ccast*M1**ncast)
    add(7,'Casting · Chvorinov solidification-time ratio',f'For a mould, Chvorinov constant C={Ccast:.2f} min/cm² and exponent n=2. Casting A has modulus V/A={M1:.4f} cm; casting B has modulus V/A={M2:.4f} cm. Find solidification-time ratio tB/tA.',tratio,'',f'Chvorinov: ts=C(V/A)^n. Therefore tB/tA=(M2/M1)²={tratio:.4f}.',k+731)
    Mcast=.014+.0006*s; mr=1.2*Mcast; tr=mr**2/Mcast**2
    add(7,'Casting riser · solidification ratio',f'A casting has modulus Mc={Mcast:.4f} m. A riser is designed with modulus Mr=1.20Mc. Using Chvorinov exponent n=2, find riser-to-casting solidification time ratio.',tr,'',f'tr/tc=(Mr/Mc)²=(1.20)²={tr:.4f}.',k+741)
    rcut=.42+.018*s; alpha=math.radians(8+1.2*s); phi=math.atan(rcut*math.cos(alpha)/(1-rcut*math.sin(alpha))); gammaS=math.tan(phi-alpha)+1/math.tan(phi)
    add(7,'Orthogonal cutting · shear strain',f'In orthogonal cutting, chip-thickness ratio r={rcut:.3f} and rake angle α={math.degrees(alpha):.1f}°. Find shear strain γ using tanφ=r cosα/(1−r sinα) and γ=tan(φ−α)+cotφ.',gammaS,'',f'tanφ={rcut:.3f}cosα/[1−{rcut:.3f}sinα]; φ={math.degrees(phi):.3f}°. γ=tan(φ−α)+cotφ={gammaS:.4f}.',k+751)
    flow=180+7*s; areaF=850+35*s; factor=1.2+.025*s; Fforge=flow*areaF*factor/1000
    add(7,'Forging · constrained load estimate',f'A forging operation has mean flow stress {flow:.1f} MPa and projected contact area {areaF} mm². Use a constraint factor of {factor:.3f}. Estimate forging load in kN.',Fforge,'kN',f'F=Cf σflow A={factor:.3f}×{flow:.1f}×{areaF}={Fforge:.4f} kN.',k+761)
    volts=24+1.5*s; amps=180+8*s; speed=5+0.25*s; etaW=.82+.01*(s%5); heat=etaW*volts*amps/(1000*speed)
    add(7,'Welding · net heat input',f'An arc-welding process uses voltage={volts:.1f} V, current={amps} A, travel speed={speed:.2f} mm/s and thermal efficiency={etaW:.3f}. Find net heat input in kJ/mm.',heat,'kJ/mm',f'H=ηVI/(1000v)={etaW:.3f}×{volts:.1f}×{amps}/(1000×{speed:.2f})={heat:.4f} kJ/mm.',k+771)
    bwg=12+0.8*s; dg=.18+.012*s; vw=18+1.2*s; us=35+2*s; mrr=bwg*dg*vw; Pgr=us*mrr
    add(7,'Grinding · power from specific energy',f'A grinding operation has width of cut {bwg:.1f} mm, depth of cut {dg:.3f} mm and work speed {vw:.1f} mm/s. Specific grinding energy={us:.1f} J/mm³. Find grinding power in W.',Pgr,'W',f'MRR=b×d×vw={mrr:.4f} mm³/s. P=u×MRR={Pgr:.4f} W.',k+781)
    Dblank=65+3*s; tbl=2.2+.15*s; tauB=260+8*s; Fblank=math.pi*Dblank*tbl*tauB/1000
    add(7,'Sheet metal · blanking force',f'A circular blank of diameter {Dblank} mm is cut from sheet thickness {tbl:.2f} mm. Shear strength of material={tauB:.1f} MPa. Neglect clearance effects. Find blanking force in kN.',Fblank,'kN',f'F=perimeter×thickness×shear strength=πDtτ={Fblank:.4f} kN.',k+791)

    # 8 Engineering Mathematics
    a=3.2+.15*s; b=1.1+.07*s; c=2.4+.11*s; d=4.1+.18*s; rhs1=12+1.4*s; rhs2=18+1.1*s; det=a*d-b*c; x=(rhs1*d-b*rhs2)/det
    add(8,'Linear algebra · simultaneous equations',f'Solve the system {a:.3f}x+{b:.3f}y={rhs1:.2f}, {c:.3f}x+{d:.3f}y={rhs2:.2f}. Find x.',x,'',f'By Cramer’s rule, x=(r₁d−br₂)/(ad−bc)={x:.5f}.',k+801)
    aa=4+0.25*s; bb=1.2+.08*s; eig=aa+bb
    add(8,'Eigenvalues · symmetric matrix',f'A symmetric matrix is [[{aa:.2f}, {bb:.2f}], [{bb:.2f}, {aa:.2f}]]. Find its larger eigenvalue.',eig,'',f'For [[a,b],[b,a]], eigenvalues are a+b and a−b. Larger eigenvalue={eig:.4f}.',k+811)
    rate=.65+.04*s; gain=5+0.35*s; tval=1.2+.1*s; yval=gain/rate*(1-math.exp(-rate*tval))
    add(8,'First-order ODE · step response',f'Solve y′+{rate:.3f}y={gain:.3f}, y(0)=0. Find y at t={tval:.2f}.',yval,'',f'y(t)=K/a[1−exp(−at)]={gain:.3f}/{rate:.3f}[1−e^(−{rate:.3f}×{tval:.2f})]={yval:.5f}.',k+821)
    # Inverse Laplace: Y(s)=K/((s+a)(s+b)); y(t)=K/(b-a)(e^-at-e^-bt)
    aa2=.8+.06*s; bb2=2.1+.09*s; K2=3.5+.2*s; tt=.7+.05*s; ylap=K2/(bb2-aa2)*(math.exp(-aa2*tt)-math.exp(-bb2*tt))
    add(8,'Laplace transform · inverse response',f'Given Y(s)={K2:.3f}/[(s+{aa2:.3f})(s+{bb2:.3f})], find y(t) at t={tt:.2f}.',ylap,'',f'Partial fractions give y(t)=K/(b−a)[e^(−at)−e^(−bt)]={ylap:.5f}.',k+831)
    # Newton iteration for x^3 - px - q = 0 from x0
    pp=4.2+.18*s; qq=1.5+.07*s; x0=2.0+.04*s; xn=x0
    for _ in range(3): xn=xn-(xn**3-pp*xn-qq)/(3*xn**2-pp)
    add(8,'Numerical methods · Newton–Raphson',f'For f(x)=x³−{pp:.3f}x−{qq:.3f}, use Newton–Raphson starting x₀={x0:.3f}. Perform three iterations and report x₃.',xn,'',f'xₙ₊₁=xₙ−f(xₙ)/f′(xₙ), f′=3x²−{pp:.3f}. Three iterations give x₃={xn:.7f}.',k+841, tol=0.002)
    # Composite Simpson on x^4 from 0 to L with 4 subintervals; exactly integrates quartic? Simpson 1/3 exact degree <=3; quartic approximate.
    Lsim=1.4+.08*s; h=Lsim/4; vals=[(i*h)**4 for i in range(5)]; sim=h/3*(vals[0]+vals[4]+4*(vals[1]+vals[3])+2*vals[2])
    add(8,'Numerical integration · Simpson 1/3 rule',f'Approximate ∫₀^{Lsim:.3f} x⁴ dx using the composite Simpson 1/3 rule with 4 equal subintervals. Report the numerical result.',sim,'',f'h={Lsim:.3f}/4={h:.5f}; I≈h/3[y₀+y₄+4(y₁+y₃)+2y₂]={sim:.6f}.',k+851)
    nn=12+2*s; prob=.18+.025*s; kk=3+(s%3); binp=math.comb(nn,kk)*prob**kk*(1-prob)**(nn-kk)
    add(8,'Probability · binomial distribution',f'Each manufactured item has independent defect probability p={prob:.3f}. For a sample of n={nn}, find the probability of exactly k={kk} defective items.',binp,'',f'P(X=k)=C(n,k)p^k(1−p)^(n−k)={binp:.7f}.',k+861, tol=0.00005)
    z=1.645+.015*s
    # Approximate normal CDF using erf, answer percent probability lower tail
    cdf=.5*(1+math.erf(z/math.sqrt(2)))
    add(8,'Normal distribution · cumulative probability',f'A standard normal variable Z is observed. Estimate P(Z<{z:.3f}) using the standard normal cumulative distribution.',cdf,'',f'Φ(z)=½[1+erf(z/√2)]={cdf:.6f}.',k+871, tol=0.002)
    csum=18+1.1*s; xmax=csum/2; prod=xmax*xmax
    add(8,'Optimization · constrained maximum',f'Two positive variables x and y satisfy x+y={csum:.2f}. Find the maximum possible product xy.',prod,'',f'For fixed sum, product is maximum at x=y=({csum:.2f}/2)={xmax:.4f}; max xy={prod:.4f}.',k+881)
    xa=1.0+.08*s; xb=2.0+.1*s; ya=.5+.04*s; yb=1.5+.06*s
    # integral of (2x+3y) over rectangle
    integ=(xb**2-xa**2)*(yb-ya)+1.5*(yb**2-ya**2)*(xb-xa)
    add(8,'Double integration · rectangular domain',f'Evaluate ∬R (2x+3y) dA over the rectangle x∈[{xa:.3f},{xb:.3f}], y∈[{ya:.3f},{yb:.3f}].',integ,'',f'Integral=(xb²−xa²)(yb−ya)+1.5(yb²−ya²)(xb−xa)={integ:.6f}.',k+891)

    # 9 Industrial Engineering
    Ddem=18000+1200*s; Sord=450+25*s; Hhold=18+1.1*s; eoq=math.sqrt(2*Ddem*Sord/Hhold)
    add(9,'Inventory · economic order quantity',f'Annual demand={Ddem} units, ordering cost=₹{Sord:.2f}/order and annual holding cost=₹{Hhold:.2f}/unit. Find EOQ in units.',eoq,'units',f'EOQ=√(2DS/H)=√[2×{Ddem}×{Sord:.2f}/{Hhold:.2f}]={eoq:.3f} units.',k+901)
    daily=42+2.5*s; sigd=8+.45*s; lead=5+(s%5); zval=1.645; ss=zval*sigd*math.sqrt(lead); rop=daily*lead+ss
    add(9,'Inventory · probabilistic reorder point',f'Mean daily demand={daily:.2f} units, daily standard deviation={sigd:.2f} units and lead time={lead} days. Assume constant lead time and 95% cycle-service level (z=1.645). Find reorder point including safety stock.',rop,'units',f'Safety stock=zσd√L=1.645×{sigd:.2f}√{lead}={ss:.3f}. ROP=dL+SS={rop:.3f} units.',k+911)
    lam=4.2+.25*s; muq=6.5+.28*s; Lq=lam**2/(muq*(muq-lam))
    add(9,'Queuing · M/M/1 mean queue length',f'A single-server system has Poisson arrival rate λ={lam:.2f}/h and exponential service rate μ={muq:.2f}/h. Find expected number of customers waiting in queue Lq.',Lq,'customers',f'Lq=λ²/[μ(μ−λ)]={lam:.2f}²/[{muq:.2f}({muq:.2f}−{lam:.2f})]={Lq:.4f}.',k+921)
    aP=2+(.2*s); mP=4+(.18*s); bP=8+(.25*s); te=(aP+4*mP+bP)/6; var=((bP-aP)/6)**2
    add(9,'PERT · expected activity time',f'For a PERT activity, optimistic time={aP:.2f} days, most likely time={mP:.2f} days and pessimistic time={bP:.2f} days. Find expected activity time in days.',te,'days',f'te=(a+4m+b)/6=({aP:.2f}+4×{mP:.2f}+{bP:.2f})/6={te:.4f} days.',k+931)
    pA=5+s%4; pB=7+(s%3); pC=4+(s%5); pD=6+(s%4); pE=3+(s%3); pF=8+(s%4); paths=[pA+pC+pE,pA+pD,pB+pF]; crit=max(paths)
    add(9,'Project planning · critical path duration',f'A project network has three complete paths with activity durations (days): Path 1: {pA}+{pC}+{pE}; Path 2: {pA}+{pD}; Path 3: {pB}+{pF}. Find project duration in days.',crit,'days',f'Path durations are {paths[0]}, {paths[1]} and {paths[2]} days. The critical path is the maximum: {crit} days.',k+941)
    annual=24000+1500*s; prod=90000+5000*s; setup=600+30*s; hold=22+1.2*s; epq=math.sqrt(2*annual*setup/(hold*(1-annual/prod)))
    add(9,'Inventory · economic production quantity',f'Annual demand={annual} units, production rate={prod} units/year, setup cost=₹{setup:.2f}/run and annual holding cost=₹{hold:.2f}/unit. Find EPQ in units.',epq,'units',f'EPQ=√[2DS/(H(1−d/p))]=√[2×{annual}×{setup:.2f}/({hold:.2f}×(1−{annual}/{prod}))]={epq:.3f} units.',k+951)
    fixed=280000+15000*s; price=95+3*s; variable=52+1.8*s; qbe=fixed/(price-variable)
    add(9,'Cost analysis · break-even quantity',f'Annual fixed cost=₹{fixed}, selling price=₹{price:.2f}/unit and variable cost=₹{variable:.2f}/unit. Find break-even production quantity in units.',qbe,'units',f'QBE=Fixed cost/(selling price−variable cost)={fixed}/({price:.2f}−{variable:.2f})={qbe:.2f} units.',k+961)
    out0=1200+75*s; in0=24+1.5*s; out1=1450+82*s; in1=25+1.3*s; prodgrowth=(out1/in1/(out0/in0)-1)*100
    add(9,'Productivity · percentage improvement',f'Before improvement, output={out0} units with {in0:.1f} labour-hours. After improvement, output={out1} units with {in1:.1f} labour-hours. Find percentage increase in labour productivity.',prodgrowth,'% ',f'Productivity change=[(out₁/in₁)/(out₀/in₀)−1]×100={prodgrowth:.3f}%.',k+971)
    xbbar=48+1.1*s; rbar=5.2+.22*s; A2=.577; ucl=xbbar+A2*rbar
    add(9,'Statistical quality · X-bar chart UCL',f'An X-bar chart has grand mean x̄̄={xbbar:.2f} mm and average range R̄={rbar:.2f} mm. For subgroup size n=5, use A₂=0.577. Find upper control limit in mm.',ucl,'mm',f'UCL=x̄̄+A₂R̄={xbbar:.2f}+0.577×{rbar:.2f}={ucl:.4f} mm.',k+981)
    Pcap=480000+25000*s; Salv=80000+5000*s; i=.08+.003*(s%5); years=5+(s%4); maint=42000+2300*s; crf=i*(1+i)**years/((1+i)**years-1); sff=i/((1+i)**years-1); euac=Pcap*crf-Salv*sff+maint
    add(9,'Replacement analysis · equivalent annual cost',f'A machine costs ₹{Pcap} initially, has salvage value ₹{Salv} after {years} years, annual maintenance ₹{maint}, and interest rate {i*100:.2f}% per year. Find equivalent uniform annual cost in ₹/year.',euac,'₹/year',f'EUAC=P(A/P,i,n)−S(A/F,i,n)+maintenance. CRF={crf:.6f}, SFF={sff:.6f}; EUAC=₹{euac:.2f}/year.',k+991)

# Write compact JavaScript data file.
out=Path(__file__).resolve().parent/'numericals.js'
out.write_text('/* 1,000 generated GATE+/ISRO-level numerical challenges: 100 per engineering subject. */\nwindow.advancedNumericals='+json.dumps(items,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
print('Generated',len(items),'questions; per world:',{w:sum(x['world']==w for x in items) for w in range(10)})
print('Size:',out.stat().st_size,'bytes')
