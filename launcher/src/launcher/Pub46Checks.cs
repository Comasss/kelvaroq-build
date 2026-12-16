// Copyright (C) 2026 the Kelvaroq contributors.
// SPDX-License-Identifier: GPL-3.0-or-later
using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

namespace Kelvaroq {
internal static class Pub46Checks {
    static void Need(string suite,bool ok,string what) { if (!ok) throw new InvalidOperationException(suite + ": " + what); }

    internal sealed class Keys {
        internal readonly byte[] Seed = SHA256.Create().ComputeHash(Encoding.ASCII.GetBytes("kelvaroq public channel self-test key"));
        internal readonly byte[] Pq = PqNative.NewIdentity();
        internal readonly string PqPublic;
        internal Keys() {
            byte[] ed, ml, kid;
            PqNative.Public(Pq,out ed,out ml,out kid);
            PqPublic = Convert.ToBase64String(ed.Concat(ml).ToArray());
        }
        internal string Classical { get { return "pub46:" + Convert.ToBase64String(TestSigner.Public(Seed)); } }
    }
    internal sealed class Saved : IDisposable {
        readonly string name = Changelog.ChannelForTests, root = Updater.RootForTests;
        readonly bool testKeys = UpdateKeys.TestKeysForTests;
        readonly Dictionary<string,string> variables = new Dictionary<string,string>(StringComparer.Ordinal);
        internal Saved(params string[] names) {
            foreach (string n in names) variables[n] = Environment.GetEnvironmentVariable(n);
        }
        public void Dispose() {
            Changelog.ChannelForTests = name; UpdateKeys.TestKeysForTests = testKeys; Updater.RootForTests = root;
            foreach (var pair in variables) Environment.SetEnvironmentVariable(pair.Key,pair.Value);
        }
    }

    internal const string Older = "0.3.1-test.45";
    static string Hex(byte[] bytes) { return BitConverter.ToString(bytes).Replace("-","").ToLowerInvariant(); }
    internal static string Sha(byte[] bytes) { using (var sha = SHA256.Create()) return Hex(sha.ComputeHash(bytes)); }
    static byte[] Gzip(byte[] content) {
        using (var memory = new MemoryStream()) {
            using (var zip = new GZipStream(memory,CompressionMode.Compress,true)) zip.Write(content,0,content.Length);
            return memory.ToArray();
        }
    }
    internal static byte[] Manifest(string version,long sequence,Dictionary<string,byte[]> content,Dictionary<string,byte[]> blobs) {
        var files = new List<object>();
        foreach (var pair in content) {
            byte[] blob = Gzip(pair.Value);
            string sha = Sha(pair.Value);
            if (blobs != null) blobs[sha] = blob;
            files.Add(new Dictionary<string,object> { {"path",pair.Key}, {"size",(long)pair.Value.Length}, {"sha256",sha}, {"blob_size",(long)blob.Length} });
        }
        var manifest = new Dictionary<string,object> { {"format",1}, {"product","kelvaroq"}, {"channel","testers"}, {"version",version},
            {"sequence",sequence}, {"published","2026-12-15T00:00:00Z"}, {"expires","2099-01-01T00:00:00Z"}, {"rollout",100},
            {"notes",new Dictionary<string,string> { {"en","Public channel self-test"} }}, {"files",files} };
        return Encoding.UTF8.GetBytes(Files.Json.Serialize(manifest));
    }
    internal static string Channel(byte[] payload,Keys keys,bool classical,byte[] pq1,string tester) {
        var signatures = new List<object>();
        if (classical) signatures.Add(new Dictionary<string,object> { {"key","pub46"}, {"sig",Convert.ToBase64String(TestSigner.Sign(keys.Seed,payload))} });
        if (pq1 != null) signatures.Add(new Dictionary<string,object> { {"key",UpdateKeys.HybridId}, {"sig",Convert.ToBase64String(pq1)} });
        var file = new Dictionary<string,object>();
        if (tester != null) file["tester"] = tester;
        file["payload"] = Convert.ToBase64String(payload);
        file["signatures"] = signatures;
        return Files.Json.Serialize(file);
    }
    internal static byte[] Pq1(byte[] payload,Keys keys) {
        return PqNative.Sign(keys.Pq,Encoding.ASCII.GetBytes("kvupd-pq1\0").Concat(payload).ToArray());
    }
}
}
