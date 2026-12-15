// Studio softboxes, brushed metal, grazing highlights and contact darkening.
// p is in rack coordinates, n in camera coordinates.
vec4 finishSurface(vec3 p, vec3 n, vec4 paint) {
    vec3 base = paint.rgb;
    float h = p.z/629.0;
    float streak = p.z + .38*p.x + .18*p.y;
    float box = exp(-pow(abs(streak-455.)/97.,2.)) + .7*exp(-pow(abs(streak-90.)/65.,2.));
    float light = .44 + .54*abs(dot(n, normalize(vec3(.4,.64,1.)))) + .15*abs(n.y);
    float rim = pow(1.-abs(n.z),3.);
    float depth = 1.-.28*clamp(p.y/260.,0.,1.);
    if(paint.a<.95){
        float reflection = smoothstep(0.,1.,box)*.24 + .055*smoothstep(380.,391.,streak);
        return vec4(vec3(.11,.13,.18)+reflection, .22 + .12*rim);
    }
    float metal = smoothstep(.35,.7,base.r);
    float grain = fract(sin(dot(floor(p*vec3(1.,1.,3.)),vec3(17.,39.,7.)))*43758.545);
    vec3 color = base*(light+.12*h+.23*box*metal+.06*grain*metal);
    color += vec3(.10,.115,.13)*(rim+.43*box+.12*h);
    color *= depth*(.77+.23*smoothstep(0.,40.,p.z));
    return vec4(color,1.);
}
