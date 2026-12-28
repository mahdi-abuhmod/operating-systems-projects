
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;

public class MultiprocessingSales {

    public static void main(String[] args) {
       
        if (args != null && args.length > 0 && "--child".equals(args[0])) {
            runChildBinary(args);
            return;
        }

        Scanner console = new Scanner(System.in);
        String folderPath = (args != null && args.length > 0) ? args[0] : null;

        if (folderPath == null || folderPath.trim().isEmpty()) {
            System.out.print("Enter dataset folder path: ");
            folderPath = console.nextLine().trim();
        }

        File dataDir = new File(folderPath);
        if (!dataDir.exists()) {
            System.out.println("Folder not found: " + dataDir.getAbsolutePath());
            return;
        }

        System.out.println("Choose a field to filter by:");
        System.out.println(" a) Region");
        System.out.println(" b) Country");
        System.out.println(" c) Item Type");
        System.out.println(" d) Sales Channel");
        System.out.print("Your choice (a/b/c/d): ");

        char choice = console.nextLine().toLowerCase(Locale.ROOT).charAt(0);

        String fieldName =
        (choice == 'a') ? "Region" :
        (choice == 'b') ? "Country" :
        (choice == 'c') ? "Item Type" :
        (choice == 'd') ? "Sales Channel" : null;
        if (fieldName == null) {
        System.out.println("Invalid choice.");
        return;
        }

        System.out.print("Enter value to match (case-insensitive): ");
        String target = console.nextLine().trim().toLowerCase(Locale.ROOT);

        System.out.print("How many child processes (2/4/8/16/20)? ");
        int children = 0;
        try {
            children = Integer.parseInt(console.nextLine().trim());
        } catch (Exception e) {
            children = 0;
        }

        if (children <= 0 || children > 20) {
            System.out.println("Unsupported value, defaulting to 2.");
            children = 2;
        }

        // prepare file list
        File[] files = dataDir.listFiles((dir, name) -> name.toLowerCase(Locale.ROOT).endsWith(".csv"));
        if (files == null || files.length == 0) {
            System.out.println("No CSV files found in " + dataDir.getAbsolutePath());
            return;
        }

        Arrays.sort(files, Comparator.comparing(File::getName));

        Path tmpDir = Paths.get(System.getProperty("java.io.tmpdir"));
        Path manifest = tmpDir.resolve("sales_manifest_" + UUID.randomUUID() + ".txt");

        List<String> manifestLines = new ArrayList<>();
        manifestLines.add("field=" + fieldName);
        manifestLines.add("target=" + target);
        manifestLines.add("children=" + children);
        manifestLines.add("folder=" + dataDir.getAbsolutePath());

        for (File f : files) {
            manifestLines.add(f.getAbsolutePath());
        }

        try {
            Files.write(manifest, manifestLines, StandardCharsets.UTF_8);
        } catch (IOException e) {
            System.err.println("Could not write manifest: " + e.getMessage());
            return;
        }

        long t0 = System.currentTimeMillis();

        try {
            String javaBin = System.getProperty("java.home") + File.separator + "bin" + File.separator + "java";
            String classpath = System.getProperty("java.class.path");
            String className = MultiprocessingSales.class.getName();

            Process[] childrenProc = new Process[children];
            BufferedReader[] childOut = new BufferedReader[children];

            for (int i = 0; i < children; i++) {
                ProcessBuilder pb = new ProcessBuilder(
                        javaBin, "-cp", classpath, className,
                        "--child", manifest.toString(), Integer.toString(i)
                );
                pb.redirectErrorStream(true);
                Process p = pb.start();
                childrenProc[i] = p;
                childOut[i] = new BufferedReader(new InputStreamReader(p.getInputStream()));
            }

            long totalOrders = 0;
            double totalRevenue = 0.0;
            double totalProfit = 0.0;

            for (int i = 0; i < children; i++) {
                long orders = Long.parseLong(childOut[i].readLine());
                double revenue = Double.parseDouble(childOut[i].readLine());
                double profit = Double.parseDouble(childOut[i].readLine());

                totalOrders += orders;
                totalRevenue += revenue;
                totalProfit += profit;
            }

            for (int i = 0; i < children; i++) {
                try {
                    childrenProc[i].waitFor();
                } catch (Exception ignore) {
                }
            }

            long elapsed = System.currentTimeMillis() - t0;

            System.out.println("\n=== Result ===");
            System.out.println("Children used : " + children);
            System.out.println("Filter field  : " + fieldName);
            System.out.println("Filter value  : \"" + target + "\"");
            System.out.println("Total orders  : " + totalOrders);
            System.out.printf(Locale.US, "Total revenue: %,.2f%n", totalRevenue);
            System.out.printf(Locale.US, "Total profit : %,.2f%n", totalProfit);
            System.out.println("Elapsed time  : " + elapsed + " ms (multiprocessing)");

        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    private static void runChildBinary(String[] args) {
        try {
            Path manifest = Paths.get(args[1]);
            int index = Integer.parseInt(args[2]);

            List<String> lines = Files.readAllLines(manifest, StandardCharsets.UTF_8);

            String fieldName = lines.get(0).substring("field=".length());
            String target = lines.get(1).substring("target=".length());
            int children = Integer.parseInt(lines.get(2).substring("children=".length()));

            long orders = 0;
            double revenue = 0.0;
            double profit = 0.0;

            for (int i = index + 4; i < lines.size(); i += children) {
                Path file = Paths.get(lines.get(i));
                if (!Files.isRegularFile(file)) {
                    continue;
                }

                try (BufferedReader br = Files.newBufferedReader(file, StandardCharsets.UTF_8)) {

                    String header = br.readLine();
                    if (header == null) {
                        continue;
                    }

                    String[] cols = header.split(",", -1);
                    int idxFilter = indexOfIgnoreCase(cols, fieldName);
                    int idxRevenue = indexOfIgnoreCase(cols, "Total Revenue");
                    int idxProfit = indexOfIgnoreCase(cols, "Total Profit");

                    if (idxFilter < 0 || idxRevenue < 0 || idxProfit < 0) {
                        continue;
                    }

                    String line;
                    while ((line = br.readLine()) != null) {
                        if (line.trim().isEmpty()) {
                            continue;
                        }

                        String[] flds = line.split(",", -1);
                        int need = Math.max(idxFilter, Math.max(idxRevenue, idxProfit));
                        if (flds.length <= need) {
                            continue;
                        }

                        if (flds[idxFilter].trim().toLowerCase(Locale.ROOT).equals(target)) {
                            orders++;
                            revenue += parseDoubleSafe(flds[idxRevenue]);
                            profit += parseDoubleSafe(flds[idxProfit]);
                        }
                    }

                } catch (IOException ex) {
                    System.err.println("Cannot read: " + file + " => " + ex.getMessage());
                }
            }

            System.out.println(orders);
            System.out.println(revenue);
            System.out.println(profit);

        } catch (Exception ignore) {

        }
    }

    private static int indexOfIgnoreCase(String[] cols, String name) {
        for (int i = 0; i < cols.length; i++) {
            if (cols[i].trim().equalsIgnoreCase(name)) {
                return i;
            }
        }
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
