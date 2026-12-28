import java.io.File;
import java.io.FileNotFoundException;//subclass related to input/output operations such as invalid input
import java.util.Locale;
import java.util.Scanner;

public class SalesNaiveApp {

    public static void main(String[] args) {

        String folderPath;
        if (args != null && args.length > 0) { // to check if you pass file path not from another app like terminal
            folderPath = args[0];
        } else {
            folderPath = null;//make it null to enter it by the app like VS code
        }

        Scanner console = new Scanner(System.in);// creat scanner object to read from console

        //Enter the folder path from user from terminal in app like VS code
        if (folderPath == null || folderPath.trim().isEmpty()) {
            System.out.print("Enter dataset folder path: ");
            folderPath = console.nextLine().trim();//to cutoff all the whitespaces
        }

        File dataDir = new File(folderPath);//from java.io.file class to creat file object (file or directory)
        if (!dataDir.exists()) {
            System.out.println("Folder not found: " + dataDir.getAbsolutePath());//to get all the path from the root
            System.out.println("Usage: java SalesNaiveApp <path-to-folder-with-csv>");
            return;
        }

        //creat a list
        System.out.println("Choose a field to filter by:");
        System.out.println("a) Region");
        System.out.println("b) Country");
        System.out.println("c) Item Type");
        System.out.println("d) Sales Channel");
        System.out.print("Your choice (a/b/c/d): ");

        String choiceLine = console.nextLine().trim();
        char choice = choiceLine.isEmpty() ? '?' : Character.toLowerCase(choiceLine.charAt(0));// convert the choice to lower case like A become a
        String fieldName;

        switch (choice) {
            case 'a': fieldName = "Region"; break;
            case 'b': fieldName = "Country"; break;
            case 'c': fieldName = "Item Type"; break;
            case 'd': fieldName = "Sales Channel"; break;
            default:
                System.out.println("Invalid choice.");
                return;
        }

        System.out.print("Enter value to match (case-insensitive): ");
        String target = console.nextLine().trim().toLowerCase(Locale.ROOT);

        //Locale.root to make the convert to lower case language-independent

        long t0 = System.currentTimeMillis();//From lang class.it returns the current time in milliseconds and the method return long value

        long orders = 0L;//to convert it to long
        double revenue = 0.0;
        double profit = 0.0;

        File[] files = dataDir.listFiles((dir, name) -> name.toLowerCase().endsWith(".csv"));//List all files in datadir that end with .csv we want
        if (files == null || files.length == 0) {
            System.out.println("No CSV files found in " + dataDir.getAbsolutePath());
            return;//if there is no file such that stop the programme
        }

        for (File f : files) {//for each loop
            Scanner s = null;//try is use try because the wrap code that might fail and send it to catch if the programme fail
            try {
                s = new Scanner(f);
                if (!s.hasNextLine()) continue;

                String header = s.nextLine();
                String[] cols = header.split(",", -1);//the -1 prevents losing empty fields at the end of a CSV line
                int idxFilter = indexOfIgnoreCase(cols, fieldName);
                int idxRevenue = indexOfIgnoreCase(cols, "Total Revenue");
                int idxProfit = indexOfIgnoreCase(cols, "Total Profit");

                if (idxFilter < 0 || idxRevenue < 0 || idxProfit < 0) continue;//if any required column is missing, skip this file

                while (s.hasNextLine()) {//Line by line read loop
                    String line = s.nextLine();
                    if (line.isEmpty()) continue;

                    String[] flds = line.split(",", -1);

                    //ensure the row has all required columns
                    int need = Math.max(idxFilter, Math.max(idxRevenue, idxProfit));
                    if (flds.length <= need) continue;

                    String value = flds[idxFilter].trim().toLowerCase(Locale.ROOT);
                    if (value.equals(target)) {
                        orders++;
                        revenue += parseDoubleSafe(flds[idxRevenue]);
                        profit += parseDoubleSafe(flds[idxProfit]);
                    }
                }

            } catch (FileNotFoundException e) {//for handle the exceptions
                System.err.println("Cannot read file: " + f.getName() + " => " + e.getMessage());//display an error message, then keep processing the remaining files
            } finally {
                if (s != null) s.close();
            }
        }

        long elapsedMs = System.currentTimeMillis() - t0;

        System.out.println("\n=== Result ===");
        System.out.println("Filter: " + fieldName + " == \"" + target + "\"");
        System.out.println("Total orders : " + orders);
        System.out.printf(Locale.US, "Total revenue: %,.2f%n", revenue);
        System.out.printf(Locale.US, "Total profit : %,.2f%n", profit);
        System.out.println("Elapsed time : " + elapsedMs + " ms (single thread)");
    }

    private static int indexOfIgnoreCase(String[] cols, String name) {
        for (int i = 0; i < cols.length; i++) {
            if (cols[i].trim().equalsIgnoreCase(name)) return i;
        }
        return -1;//returns the zero-based index of that column, or -1 if not found.
    }

    // safely convert a string value to double
    private static double parseDoubleSafe(String s) {
        try {
            return Double.parseDouble(s.replace("\"", "").trim());//removes quotes and trims spaces
        } catch (Exception e) {
            return 0.0;
        }
    }
}
