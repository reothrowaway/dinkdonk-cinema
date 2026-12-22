// Corrections for the two baked draft 16 states, in hall-local coordinates.
// The route B meshes have their own lighting and do not use this shader.
export const auditoriumLight=`
 float houseMask=0.;
 vec3 houseLight(vec3 diffuse,vec3 spec,vec3 glow,vec3 n,float dim){
   float x=local.x,y=local.y,z=local.z;
   vec3 base=diffuse+spec;
   // Four otherwise isolated opal tubes. Spread on the wall is wider
   // near the mount, with the fabric ridges catching more light.
   if(x<.31&&z>.1&&z<14.9){
     vec2 lamp=z<3.42?vec2(1.2,5.307):z<7.875?vec2(5.65,5.402):
               z<11.9?vec2(10.1,5.797):vec2(13.7,5.988);
     vec2 delta=vec2(z,y)-lamp;
     float light=exp(-1.65*delta.x*delta.x-2.12*delta.y*delta.y);
     float ridge=.21+.79*abs(n.x);
     float inner=exp(-7.*delta.x*delta.x-3.*delta.y*delta.y);
     if(x<.048&&y<6.66){
       light*=1.-smoothstep(6.32,6.65,y);
       base+=ridge*(light+.52*inner)*mix(vec3(.77,.201,.01),vec3(.125,.0001,.008),dim);
       base+=mix(vec3(.003,.0004,.0005),vec3(.0012,.0002,.0003),dim);
     }
     if(y<3.8&&z>2.3&&x<.14)
       base+=mix(vec3(.037,.0001,.0001)*(.16+.71*exp(-.113*(z-7.85)*(z-7.85))),vec3(.004,.0002,.0002),dim);
     // Keep the tube housing dark against the illuminated folds.
     if(x>.048&&x<.127&&abs(delta.x)<.093&&abs(delta.y)<.54)
       base*=.26;
     #ifdef FINISH_sconce
      glow=mix(vec3(6.9,3.35,1.21),vec3(5.5,.26,.31),dim);
     #endif
     // Red exit lettering and its narrow pool above the fire door.
     vec2 door=vec2(z-1.65,y-2.396);
     if(abs(door.x)<.79&&abs(door.y)<1.){
       if(abs(x-.14)<.003&&abs(door.y)<.076)glow=vec3(2.3,.42,.09);
       base+=vec3(.091,.003,.001)*mix(.19,1.,dim)*exp(-4.*door.x*door.x-8.*door.y*door.y);
     }
   }
   if((abs(x-2.962)<.003&&abs(y-2.007)<.061&&abs(z-8.695)<.25)
      ||(abs(x-2.866)<.003&&abs(y-1.149)<.057&&abs(z-10.186)<.22))
     glow=vec3(1.02,3.8,.72);
   // Corridor lamps, lit poster glass and three pools on the runner.
   if(z>14.94&&x<2.6){
     float dz=min(abs(z-17.2),abs(z-19.3));
     float center=clamp(round((z-16.15)/2.1),0.,2.)*2.1+16.15;
     float panel=z-center;
     float lamp=exp(-3.1*dz*dz-3.1*(y-1.83)*(y-1.83));
     float wash=exp(-4.*panel*panel-2.1*(y-1.85)*(y-1.85));
     if(x<.46&&y>.09){
       base*=mix(vec3(.79,.33,.13),vec3(.17,.13,.06),dim);
       base+=vec3(.26,.123,.02)*lamp*mix(1.,.23,dim);
       base+=vec3(.025,.013,.004)*wash*mix(1.,.42,dim);
       if(y<.91)base=diffuse*mix(vec3(.29,.43,.42),vec3(.05),dim);
       if(x>.353&&abs(panel)<.36&&abs(y-1.6)<.52){
         base=diffuse*mix(.82,.55,dim)+spec*.68;
       }
       if(x>.392&&dz<.055&&abs(y-1.83)<.088)glow=vec3(6.6,3.54,.95);
     }
     if(y<.01&&y>-.01){
       float edge=exp(-1.3*(x-1.38)*(x-1.38));
       float pool=edge*(.17+.83*exp(-1.07*panel*panel));
       base=mix(base*vec3(1.14,.91,.39)+edge*vec3(.011,.005,.001),
                .09*base+vec3(.001,.024,.026)*pool,dim);
     }
   }
   // The tree is beside the speaker cabinet, outside the projection.
   // Hold back the oversized lens bakes so needles show between bulbs.
   bool tree=x>16.05&&z<1.26&&y<3.6;
   #ifdef FINISH_bulbs
     glow=vec3(7.35,3.49,.38)*mix(1.,.47,dim);
     if(tree){
       if(y>2.83)discard;
       float glass=abs(dot(n,vec3(.61237,.5,.61237)));
       glow*=.007+.35*smoothstep(.755,.99,glass);
     }
     base*=.26;
   #endif
   #if defined(FINISH_pine) || defined(FINISH_ornaments)
     // Stable, room-space flecks break up the low density pine charts.
     vec2 spruce=vec2(x<.6?z:x,y);
     vec2 st=spruce*vec2(6.05,5.94);
     st+=.21*sin(st.yx*1.4);
     vec2 tile=floor(st);
     vec2 seed=fract(sin(vec2(dot(tile,vec2(37.1,77.3)),dot(tile,vec2(91.4,8.2))))*1458.27);
     vec2 unit=fract(st)-.5+.51*(seed-.5);
     float radius=length(unit);
     float mottled=.52+.14*sin(23.*spruce.x+6.*sin(13.*y))+.45*(seed.y-.5);
     float bead=(1.-smoothstep(.23,.4,radius))*step(.64,seed.x);
     float specSpot=exp(-60.*dot(unit-vec2(.09,.105),unit-vec2(.09,.105)));
     float glint=step(.89,seed.x)*specSpot;
     vec3 metal=seed.y>.48?vec3(.57,.0003,.0001):vec3(.43,.11,.004);
     base*=.22+.43*mottled;
     base+=vec3(.028,.012,.002)*mottled*mix(1.,.72,dim);
     base=mix(base,metal*mix(.78,.117,dim),bead);
     glow=glow*.12+vec3(5.3,3.26,.42)*glint*mix(1.,.32,dim);
     glow+=vec3(.32,.102,.008)*bead*specSpot;
     base*=mix(1.,.88,dim);
     float scatter=exp(-5.*dot(unit,unit))*step(.89,seed.x);
     base+=vec3(.16,.064,.005)*scatter*mix(1.,.27,dim);
   #endif
   #ifdef FINISH_ornaments
     if(y>3.13&&abs(x+z-17.31)<.05)glow=vec3(12.,7.,1.4);
   #endif
   #ifdef FINISH_pine
     if(tree&&y>3.083)discard;
   #else
   if(x>15.1&&z<1.75&&y<3.6){
     vec3 delta=(local-vec3(16.81,1.21,.68))*vec3(1.05,.82,1.18);
     float fall=exp(-dot(delta,delta))*smoothstep(15.1,15.54,x)*(1.-smoothstep(1.43,1.75,z));
     base+=vec3(.145,.045,.006)*fall*mix(1.,.25,dim);
   }
   #endif
   // The front bank is level. The raised rows start at v=5.9 and
   // use the same 0.8 m seat pitch in each of the three blocks.
   if(z>2.18&&z<14.94&&x>0.&&x<17.5&&y>.31){
     bool front=z<4.4;
     float row=front?0.:clamp(round((z-5.9)/1.4),0.,6.);
     float depth=front?2.9:5.9+row*1.4;
     float floorY=(front?24.:64.+row*16.)/sqrt(5400.);
     float h=y-floorY;
     float block=x<3.45?.8:x>15.1?16.1:4.5;
     float last=block<1.?2.:block>15.?1.:12.;
     float chair=block+.8*clamp(round((x-block)/.8),0.,last);
     float dx=x-chair,dz=z-depth;
     if((front||row>=3.||block>.8)&&abs(dx)<.56&&abs(dz)<.7){
       if(abs(h)<.011&&n.y>.45){
         vec2 foot=vec2(dx/.256,(dz-.05)/.241);
         vec2 seat=vec2(dx/.356,(dz-.087)/.418);
         float contact=.48*exp(-dot(foot,foot))+.46*exp(-dot(seat,seat));
         base*=1.-.78*contact;
         float fade=(1.-smoothstep(.41,.68,abs(dz)))*(1.-smoothstep(.32,.54,abs(dx)));
         base+=mix(vec3(.024,.004,.003),vec3(.001,.0004,.0008),dim)*fade*(1.-contact);
       }
       #ifdef FINISH_velvet
         float crown=smoothstep(.61,.86,h);
         float curve=clamp(1.-dx*dx*11.,0.,1.);
         float edge=exp(-186.*(abs(dx)-.267)*(abs(dx)-.267));
         // Keep the upholstery dark at the seams. Soften the black baked
         // labels with the same reflected red as the adjacent velvet.
         base*=mix(vec3(.67,.68,.77),vec3(.35,.38,.54),dim)*(.61+.39*curve);
         float face=exp(-19.*(h-.55)*(h-.55))*curve;
         base+=mix(vec3(.039,.002,.003),vec3(.002,.0003,.0005),dim)*face;
         base+=mix(vec3(.038,.004,.003),vec3(.019,.003,.006),dim)*(.08+.92*crown);
         base+=edge*vec3(.024,.003,.005)*mix(.73,.49,dim);
       #endif
       if(h>.387&&h<.592&&abs(dx)>.215&&abs(dx)<.303)
         base+=vec3(.004,.008,.015)*dim;
       if(h>.02&&h<.407&&abs(dx)<.27)
         base+=mix(vec3(.011,.005,.003),vec3(.001,.0006,.001),dim);
     }
     float aisle=min(abs(x-3.475),abs(x-15.15));
     if(aisle<.67&&z>4.49&&z<14.16){
       bool start=z<5.9;
       float stepZ=start?.35:.7;
       float index=floor((z-(start?4.5:5.9))/stepZ);
       float lip=(start?4.513:5.913)+stepZ*index;
       float rise=(start?34.+10.*index:72.+8.*index)/sqrt(5400.);
       float dist=z-lip;
       float height=y-rise;
       bool insert=abs(height)<.016&&dist<.018&&aisle<.429;
       if(insert){
         float cap=smoothstep(.34,.411,aisle);
         glow=vec3(1.,.29,.052)*(.015+3.45*cap)*mix(.36,1.07,dim);
       }
       float landing=exp(-8.*abs(height)-4.5*abs(dist)-10.*(aisle-.39)*(aisle-.39));
       base=base*mix(vec3(.8,.62,.58),vec3(.49,.39,.39),dim)+vec3(.081,.015,.002)*landing;
       if(insert)
         base+=vec3(.064,.014,.001)*mix(1.,.24,dim);
     }
   }
   // Light from the screen falls on the stage edge and the center
   // of the cross aisle. The film aperture is drawn after this pass.
   if(z<5.2&&abs(y-.327)<.004&&x>0.&&x<17.5){
     // Burgundy bounce and low-contrast threads across the front runner.
     base*=mix(vec3(.85,.69,.79),vec3(.82,.72,.84),dim);
     base+=mix(vec3(.01,.003,.002),vec3(.002,.0005,.001),dim);
   }
   if(z<2.8&&y<.38&&x>0.&&x<17.5){
     float width=smoothstep(3.7,5.4,x)*(1.-smoothstep(13.45,15.15,x));
     float apron=exp(-2.39*abs(z-.79));
     base+=vec3(.001,.044,.033)*width*apron*dim;
     base*=1.-.74*dim*(1.-width)*(1.-smoothstep(1.7,2.77,z));
   }
   // The planter bases catch the warm return below the red bracts.
   if(z<1.38&&y<1.82&&y>.4){
     float pot=min(length(local.xz-vec2(2.2,.66)),length(local.xz-vec2(15.91,1.15)));
     float amount=(1.-smoothstep(.59,.87,pot))*smoothstep(.4,.55,y);
     float brass=1.-smoothstep(.62,.84,y);
     base*=mix(vec3(1.),vec3(.32,.003,.002)+brass*vec3(.18,.15,.03),amount);
     glow*=1.-.96*amount;
     base+=vec3(.052,.019,.001)*brass*amount*mix(1.,.23,dim);
   }
   if(z<.12&&y>1.3&&x>2.4&&x<16.2){
     #ifndef FINISH_screen
       base*=vec3(.63,.78,.71);
     #endif
   }
   // The metal boxes and red ribbon folds are separate from the lamps.
   if(x<.40&&x>.24&&y>2.9&&z<14.94){
     #if !defined(FINISH_pine) && !defined(FINISH_bulbs)
       base*=vec3(.72,.084,.047);
     #endif
   }
   #ifdef FINISH_cart
     // The cleaning cart's yellow and red (queue 128): the tone curve pales strong colors, its greys stay as they are.
     float most=max(base.r,max(base.g,base.b)),least=min(base.r,min(base.g,base.b));
     float strong=smoothstep(.72,.93,1.-least/max(most,.0001));
float yellow=strong*smoothstep(.22,.42,base.g/max(base.r,.0001));
     base=mix(base,vec3(base.r*.92,base.g*1.17,base.b-.21*base.r),yellow);
   #endif
   float peak=max(glow.r,max(glow.g,glow.b));
   houseMask=max(houseMask,smoothstep(1.2,3.,peak));
   return base+glow;
 }
`;
