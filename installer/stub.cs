// Заглушка вместо Plavno.exe: проверяет установщик, пока программа не собрана.
using System; using System.IO; using System.Threading;
class Stub {
    static void Main(string[] a) {
        string data = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "Plavno Desktop");
        Directory.CreateDirectory(data);
        File.AppendAllText(Path.Combine(data, "stub.txt"), string.Join(" ", a) + "\n");
        string stop = Path.Combine(data, "stop");
        if (a.Length > 0) { if (a[0] == "-quit") File.WriteAllText(stop, ""); return; }
        File.Delete(stop);
        while (!File.Exists(stop)) Thread.Sleep(200);
    }
}
