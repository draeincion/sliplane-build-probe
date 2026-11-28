public class App {
    public static void main(String[] args) {
        try {
            Integer.parseInt("not-a-number-xyz");
        } catch (Exception e) {
        }
    }
}
