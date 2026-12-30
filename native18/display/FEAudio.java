// One-way PCM only. The session owns stdin (a fixed FIFO), with no commands,
// media files, microphone, volume policy changes or guest-selected paths.
import android.media.AudioAttributes;
import android.media.AudioFormat;
import android.media.AudioTrack;
import java.io.FileInputStream;
import java.io.FileDescriptor;

public final class FEAudio {
    static AudioTrack create() {
        int stereo = AudioFormat.CHANNEL_OUT_STEREO;
        int pcm = AudioFormat.ENCODING_PCM_16BIT;
        int size = AudioTrack.getMinBufferSize(48000, stereo, pcm);
        if (size <= 0) throw new IllegalStateException("PCM format unavailable");
        AudioTrack track = new AudioTrack.Builder()
            .setAudioAttributes(new AudioAttributes.Builder()
                .setUsage(AudioAttributes.USAGE_MEDIA)
                .setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build())
            .setAudioFormat(new AudioFormat.Builder().setSampleRate(48000)
                .setChannelMask(stereo).setEncoding(pcm).build())
            .setBufferSizeInBytes(Math.max(9600, size * 2))
            .setTransferMode(AudioTrack.MODE_STREAM).build();
        track.setVolume(0.35f);
        return track;
    }
    public static void main(String[] args) {
        AudioTrack track = null;
        try (FileInputStream in = new FileInputStream(FileDescriptor.in)) {
            byte[] buf = new byte[3840];
            int remain = 0;
            boolean reported = false;
            while (true) {
                int n = in.read(buf, remain, buf.length - remain);
                if (n < 0) break;
                int total = remain + n;
                int len = total & ~3;
                remain = total - len;
                if (len == 0) continue;
                if (track == null) {
                    track = create();
                    track.play();
                    System.err.println("OE_AUDIO AudioTrack opened stereo 48000");
                }
                for (int off = 0; off < len;) {
                    int written = track.write(buf, off, len - off, AudioTrack.WRITE_BLOCKING);
                    if (written <= 0) throw new IllegalStateException("PCM write failed");
                    off += written;
                }
                if (!reported) {
                    for (int i = 0; i < len; ++i) if (buf[i] != 0) {
                        System.err.println("OE_AUDIO nonzero PCM submitted");
                        reported = true;
                        break;
                    }
                }
                System.arraycopy(buf, len, buf, 0, remain);
            }
        } catch (Throwable t) {
            System.err.println("OE_AUDIO output unavailable " + t.getClass().getSimpleName());
        } finally {
            if (track != null) track.release();
        }
    }
}
