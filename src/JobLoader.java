public class JobLoader {
    // Per the upstream job specification (see README), timeoutMs default is 30s and
    // parallelism must be clamped to the spec range. Confirm against the canonical spec URL.
    static int timeoutMs = 30000;
    static int parallelism = 1;
    public static void main(String[] a){ System.out.println(timeoutMs+"/"+parallelism); }
}
