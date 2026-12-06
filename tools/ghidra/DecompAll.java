// Decompile every function and write one C file per 0x100000-byte address bucket plus an index.
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
import java.io.*;
import java.util.*;

public class DecompAll extends GhidraScript {
    @Override
    public void run() throws Exception {
        String out = getScriptArgs().length > 0 ? getScriptArgs()[0] : "decomp";
        new File(out).mkdirs();
        DecompInterface di = new DecompInterface();
        DecompileOptions opt = new DecompileOptions();
        di.setOptions(opt);
        di.toggleCCode(true);
        di.toggleSyntaxTree(false);
        di.setSimplificationStyle("decompile");
        di.openProgram(currentProgram);
        Map<Long, PrintWriter> files = new HashMap<>();
        PrintWriter idx = new PrintWriter(new FileWriter(new File(out, "index.tsv")));
        idx.println("address\tname\tsize\tfile\tstatus");
        FunctionIterator it = currentProgram.getFunctionManager().getFunctions(true);
        int n = 0, ok = 0, total = currentProgram.getFunctionManager().getFunctionCount();
        while (it.hasNext() && !monitor.isCancelled()) {
            Function f = it.next();
            long a = f.getEntryPoint().getOffset();
            long bucket = a >>> 20;
            String fname = String.format("%09x.c", bucket << 20);
            PrintWriter w = files.get(bucket);
            if (w == null) {
                w = new PrintWriter(new BufferedWriter(new FileWriter(new File(out, fname))));
                w.println("// Ghidra decompilation of BattlefrontIII.exe v0.4.2 — not compilable as-is");
                files.put(bucket, w);
            }
            String status = "ok";
            try {
                DecompileResults r = di.decompileFunction(f, 120, monitor);
                if (r != null && r.decompileCompleted() && r.getDecompiledFunction() != null) {
                    w.printf("%n// ==== %s @ %08x ====%n", f.getName(), a);
                    w.println(r.getDecompiledFunction().getC());
                    ok++;
                } else {
                    status = "fail:" + (r == null ? "null" : r.getErrorMessage().replace('\n', ' ').replace('\t', ' '));
                    w.printf("%n// ==== %s @ %08x ==== DECOMPILE FAILED: %s%n", f.getName(), a, status);
                }
            } catch (Exception e) {
                status = "exc:" + e.getClass().getSimpleName();
            }
            idx.printf("%08x\t%s\t%d\t%s\t%s%n", a, f.getName(), f.getBody().getNumAddresses(), fname, status);
            if (++n % 2000 == 0) { println("decompiled " + n + "/" + total + " ok=" + ok); idx.flush(); }
        }
        for (PrintWriter w : files.values()) w.close();
        idx.close();
        di.dispose();
        println("DONE " + n + " functions, ok=" + ok);
    }
}
