// Vertex coordinates are (128,32), (224,224), (32,224) in Vulkan rows.
// Sample centers never lie on the two sloping edges.
static int triangle(const unsigned char *data, int gl) {
    int wrong=0;
    for (int row=0; row<256; row++) {
        int y=gl ? 255-row : row;
        for (int x=0; x<256; x++) {
            const unsigned char *p=data+4*(row*256+x);
            int inside=y<224 && 2*abs(2*x-255)<2*y+1-64;
            int match=inside ? p[0]==255 && p[1]>=127 && p[1]<=128 && p[2]==0 :
                               p[0]==0 && p[1]==0 && p[2]==255;
            if (!match || p[3]!=255) wrong++;
        }
    }
    printf("OE_GPU wrong positions or colors %d/65536\n",wrong);
    return !wrong;
}
