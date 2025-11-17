size = [75,50,1];
minkowski() {
	scale([0.96,0.94 ,0.8]) {
		translate(size/-2) { 
			difference() {
				translate([0,0,15]) { cube(size); }
				translate([5,6,14]) { cube([25,17, 4]); }
				translate([40,14,14]) { cylinder(4,8,8); }
				translate([60,14,14]) { cylinder(4,8,8); }
			}
			difference() {
				cube([size[0],size[1],15]);
				translate([.25,.25,-1]) {
					cube([size[0]-.5,size[1]-.5,17]);
				}
			}
		}
	};
	sphere(1.5);
}

