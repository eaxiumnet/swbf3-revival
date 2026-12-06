// Rename host functions from host_guest_map.tsv: name -> sanitized guest name + "_g<guestaddr>",
// unnamed recompiled fns -> "ppc_<guestaddr>". Adds a plate comment listing all folded guest addresses.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.*;
import ghidra.program.model.symbol.SourceType;
import java.nio.file.*;
import java.util.*;

public class ExeNames extends GhidraScript {
    @Override
    public void run() throws Exception {
        List<String> lines = Files.readAllLines(Paths.get(getScriptArgs()[0]));
        int renamed = 0, created = 0;
        for (String l : lines.subList(1, lines.size())) {
            String[] c = l.split("\t", -1);
            Address a = toAddr(Long.parseLong(c[0], 16));
            String g0 = c[1].split(",")[0];
            String nm = c[2].isEmpty() ? "ppc_" + g0
                : c[2].replaceAll(" [(]used by .*[)]$", "").replaceAll("[^A-Za-z0-9_:~]", "_").replace("::", "__") + "_g" + g0;
            Function f = getFunctionAt(a);
            if (f == null) { f = createFunction(a, null); created++; }
            if (f == null) continue;
            f.setName(nm, SourceType.USER_DEFINED);
            f.setComment("PPC guest: " + c[1] + (c[2].isEmpty() ? "" : "\nsymbol: " + c[2]));
            renamed++;
        }
        println("renamed " + renamed + ", created " + created);
    }
}
