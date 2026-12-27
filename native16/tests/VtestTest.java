import java.io.*;
import java.net.*;
import java.nio.channels.*;
import com.fahadali.oneos.ui.Vtest;
public class VtestTest{
    public static void main(String[] args)throws Exception{
        try(SocketChannel s=SocketChannel.open(UnixDomainSocketAddress.of(args[0]))){
            String renderer=Vtest.verify(Channels.newInputStream(s),Channels.newOutputStream(s));
            if(!renderer.toLowerCase().contains("llvmpipe") || Vtest.isTarget(renderer))throw new AssertionError(renderer);
            System.out.println("PASS software renderer identified and excluded: "+renderer);
            System.out.println("PASS packaged Java client, two VirGL surface clears and pixel readbacks");
        }
        if(!Vtest.isTarget("ANGLE ((Samsung Xclipse 540) on Vulkan 1.3.304)"))throw new AssertionError();
        for(String invalid:new String[]{"Xclipse 5400","Samsung Xclipse 540 SwiftShader","Adreno","Mali",""})
            if(Vtest.isTarget(invalid))throw new AssertionError(invalid);
        for(int size:new int[]{0,64,128}){
            byte[] data=new byte[size];
            for(int i=0;i<size;i+=4){data[i]=data[i+2]=data[i+3]=(byte)255;}
            try{
                Vtest.verify(new ByteArrayInputStream(data),new ByteArrayOutputStream());
                throw new AssertionError("corrupt readback accepted");
            }catch(IOException expected){}
        }
        byte[] frames=new byte[128];
        for(int p=0;p<128;p+=4){
            frames[p+3]=(byte)255;
            if(p<64)frames[p]=frames[p+2]=(byte)255; else frames[p+1]=(byte)255;
        }
        for(int n:new int[]{0,1385,65538}){
            ByteArrayOutputStream buf=new ByteArrayOutputStream();
            buf.write(frames);
            DataOutputStream d=new DataOutputStream(buf);
            d.writeInt(Integer.reverseBytes(n));d.writeInt(Integer.reverseBytes(2));
            d.write(new byte[1384]);
            try{
                Vtest.verify(new ByteArrayInputStream(buf.toByteArray()),new ByteArrayOutputStream());
                throw new AssertionError("invalid caps accepted");
            }catch(IOException expected){}
        }
        System.out.println("PASS missing, oversized and empty renderer records rejected");
        System.out.println("PASS empty, truncated and stale color responses rejected");
    }
}
