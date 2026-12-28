import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

public class MultithreadingSales {

    public static void main(String[] args) {
        Scanner console = new Scanner(System.in);

        String folderPath = (args != null && args.length > 0) ? args[0] : null;
        if (folderPath == null || folderPath.trim().isEmpty()) {
            System.out.print("Enter dataset folder path: ");
            folderPath = console.nextLine().trim();
        }

        File dataDir = new File(folderPath);
        if (!dataDir.isDirectory()) {
            System.out.println("Folder not found: " + dataDir.getAbsolutePath());
            return;
        }

        System.out.println("Choose a field to filter by:");
        System.out.println("a) Region");
        System.out.println("b) Country");
        System.out.println("c) Item Type");
        System.out.println("d) Sales Channel");
        System.out.print("Your choice (a/b/c/d): ");
        char choice = console.nextLine().trim().toLowerCase(Locale.ROOT).charAt(0);

        String fieldName =
                switch (choice) {
                    case 'a' -> "Region";
                    case 'b' -> "Country";
                    case 'c' -> "Item Type";
                    case 'd' -> "Sales Channel";
                    default -> null;
                };

        if (fieldName == null) {
            System.out.println("Invalid choice.");
            return;
        }

        System.out.print("Enter value to match (case-insensitive): ");
        String targetLower = console.nextLine().trim().toLowerCase(Locale.ROOT);

        System.out.print("How many threads (2/4/8/16/20)? ");
        int threads;
        try {
            threads = Integer.parseInt(console.nextLine().trim());
        } catch (Exception e) {
            threads = 2;
        }
        if (!(threads == 2 || threads == 4 || threads == 8 || threads == 16 || threads == 20)) {
            System.out.println("Unsupported value, defaulting to 2.");
            threads = 2;
        }

        File[] files = dataDir.listFiles((dir, name) -> name.toLowerCase(Locale.ROOT).endsWith(".csv"));
        if (files == null || files.length == 0) {
            System.out.println("No CSV files found in: " + dataDir.getAbsolutePath());
            return;
        }

        Arrays.sort(files, Comparator.comparing(File::getName));

        long t0 = System.currentTimeMillis();

        Worker[] workers = new Worker[threads];
        Thread[] th = new Thread[threads];
        for (int i = 0; i < threads; i++) {
            workers[i] = new Worker(files, i, threads, fieldName, targetLower);
            th[i] = new Thread(workers[i], "worker-" + i);
            th[i].start();
        }

        // joinable threads: انتظار انتهاء كل خيط
        for (int i = 0; i < threads; i++) {
            try {
                th[i].join();
            } catch (InterruptedException ie) {
                Thread.currentThread().interrupt();
            }
        }

        long totalOrders = 0L;
        double totalRevenue = 0.0;
        double totalProfit = 0.0;
        for (Worker w : workers) {
            totalOrders += w.orders;
            totalRevenue += w.revenue;
            totalProfit += w.profit;
        }

        long elapsedMs = System.currentTimeMillis() - t0;

        System.out.println("\n=== Result ===");
        System.out.println("Threads used  : " + threads);
        System.out.println("Filter field  : " + fieldName + " == \"" + targetLower + "\"");
        System.out.println("Total orders  : " + totalOrders);
        System.out.printf(Locale.US, "Total revenue: %,.2f%n", totalRevenue);
        System.out.printf(Locale.US, "Total profit : %,.2f%n", totalProfit);
        System.out.println("Elapsed time  : " + elapsedMs + " ms");
    }

    // عامل لكل "ثريد" يمشي بخطوة stride مثل ما قسمنا الملفات في نسخة الـ processes
    static class Worker implements Runnable {
        final File[] files;
        final int start, stride;
        final String fieldName, targetLower;

        long orders = 0L;
        double revenue = 0.0, profit = 0.0;

        Worker(File[] files, int start, int stride, String fieldName, String targetLower) {
            this.files = files;
            this.start = start;
            this.stride = stride;
            this.fieldName = fieldName;
            this.targetLower = targetLower;
        }

        @Override
        public void run() {
            for (int i = start; i < files.length; i += stride) {
                File f = files[i];
                try (BufferedReader br = new BufferedReader(
                        new InputStreamReader(new FileInputStream(f), StandardCharsets.UTF_8))) {

                    String header = br.readLine();
                    if (header == null) continue;

                    String[] cols = header.split(",", -1);
                    int idxFilter = indexOfIgnoreCase(cols, fieldName);
                    int idxRevenue = indexOfIgnoreCase(cols, "Total Revenue");
                    int idxProfit = indexOfIgnoreCase(cols, "Total Profit");
                    if (idxFilter < 0 || idxRevenue < 0 || idxProfit < 0) continue;

                    String line;
                    while ((line = br.readLine()) != null) {
                        if (line.isEmpty()) continue;
                        String[] flds = line.split(",", -1);
                        int need = Math.max(idxProfit, Math.max(idxRevenue, idxFilter));
                        if (flds.length <= need) continue;

                        if (flds[idxFilter].trim().equalsIgnoreCase(targetLower)) {
                            orders++;
                            revenue += parseDoubleSafe(flds[idxRevenue]);
                            profit += parseDoubleSafe(flds[idxProfit]);
                        }
                    }
                } catch (IOException e) {
                    System.err.println("Cannot read: " + f.getName() + " => " + e.getMessage());
                }
            }
        }
    }

    private static int indexOfIgnoreCase(String[] cols, String name) {
        for (int i = 0; i < cols.length; i++)
            if (cols[i].trim().equalsIgnoreCase(name)) return i;
        return -1;
    }

    private static double parseDoubleSafe(String s) {
        try {
            return Double.parseDouble(s.replace("\"", "").trim());
        } catch (Exception e) {
            return 0.0;
        }
    }
}
