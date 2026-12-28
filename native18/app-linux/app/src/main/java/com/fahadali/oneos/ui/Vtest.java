package com.fahadali.oneos.ui;

import java.io.*;

// Standard VirGL vtest v0, little endian. One 4x4 RGBA8 render target.
// First clear verifies R/B/alpha, second clear detects stale or cached readback.
public final class Vtest {
    private static void send(OutputStream out, int command, int... body) throws IOException {
        DataOutputStream d = new DataOutputStream(out);
        d.writeInt(Integer.reverseBytes(body.length));
        d.writeInt(Integer.reverseBytes(command));
        for (int w : body) d.writeInt(Integer.reverseBytes(w));
        d.flush();
    }
    public static String verify(InputStream in, OutputStream out) throws IOException {
        // CREATE_RENDERER carries a byte count instead of a dword count.
        out.write(new byte[]{4,0,0,0,8,0,0,0,'F','E','1','3'});
        send(out,2,1,2,67,10,4,4,1,1,0,0); // RESOURCE_CREATE
        send(out,6,0x50801,1,1,67,0,0, 0x30005,1,0,1); // surface and framebuffer
        DataInputStream d = new DataInputStream(in);
        byte[] pixels = new byte[64];
        for (int i=0; i<2; i++) {
            int one=Float.floatToIntBits(1f), rb=i==0?one:0, g=i==0?0:one;
            send(out,6,0x80007,4,rb,g,rb,one,0,0,0);
            send(out,4,1,0,16,64,0,0,0,4,4,1,64);
            d.readFully(pixels);
            for (int p=0; p<64; p+=4) {
                if ((pixels[p]&255)!=(1-i)*255 || (pixels[p+1]&255)!=i*255 ||
                     pixels[p+2]!=pixels[p] || (pixels[p+3]&255)!=255)
                    throw new IOException("Wrong VirGL pixels in pass "+(i+1));
            }
        }
        // vtest_send_caps2 reports byte size + 1 and capset ID 2.
        // offsetof(struct virgl_caps_v2, renderer) in virgl_hw.h is 696.
        send(out,9);
        int size=Integer.reverseBytes(d.readInt())-1;
        if(Integer.reverseBytes(d.readInt())!=2 || size<760 || size>65536)
            throw new IOException("Unexpected VirGL capability reply");
        byte[] caps=new byte[size];
        d.readFully(caps);
        int end=696;
        while(end<760 && caps[end]!=0) {
            if(caps[end]<32 || caps[end]>126)throw new IOException("Invalid renderer text");
            end++;
        }
        if(end==696 || end==760)throw new IOException("No complete VirGL renderer name");
        return new String(caps,696,end-696,java.nio.charset.StandardCharsets.US_ASCII);
    }

    public static boolean isTarget(String name){
        return name.matches("(?i).*\\bXclipse\\s+540\\b.*") &&
            !name.matches("(?i).*(swiftshader|llvm|softpipe|software|swrast|lavapipe|mali|adreno).*");
    }
}
