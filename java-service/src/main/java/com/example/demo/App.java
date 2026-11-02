package com.example.demo;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.google.common.collect.ImmutableList;
import com.google.common.io.Files;
import com.google.gson.Gson;
import org.apache.commons.collections.CollectionUtils;
import org.apache.commons.io.FileUtils;
import org.apache.commons.text.StringSubstitutor;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;
import org.yaml.snakeyaml.Yaml;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Map;

public class App {
    private static final Logger LOG = LogManager.getLogger(App.class);

    public static String interpolate(String template) {
        // commons-text: StringSubstitutor with default lookups (Text4Shell sink)
        return StringSubstitutor.createInterpolator().replace(template);
    }

    @SuppressWarnings("unchecked")
    public static Map<String, Object> parseJson(String json) throws Exception {
        return new ObjectMapper().readValue(json, Map.class);
    }

    public static Object parsePolymorphic(String json) throws Exception {
        ObjectMapper mapper = new ObjectMapper();
        mapper.enableDefaultTyping(); // jackson-databind polymorphic typing sink
        return mapper.readValue(json, Object.class);
    }

    public static Object parseYaml(String yaml) {
        return new Yaml().load(yaml); // snakeyaml unsafe constructor
    }

    public static void main(String[] args) throws Exception {
        String input = args.length > 0 ? args[0] : "${java:version}";
        LOG.info("User input: {}", input); // log4j message lookup
        System.out.println("Interpolated: " + interpolate(input));
        System.out.println("JSON: " + parseJson("{\"name\":\"demo\"}"));
        System.out.println("YAML: " + parseYaml("key: value"));

        List<String> items = ImmutableList.of("a", "b", "c");
        System.out.println("Not empty: " + CollectionUtils.isNotEmpty(items));

        File tmp = Files.createTempDir(); // guava CVE-2020-8908
        System.out.println("Temp dir: " + tmp.getAbsolutePath());

        File note = new File(tmp, "note.txt");
        FileUtils.writeStringToFile(note, "service ready", StandardCharsets.UTF_8);
        System.out.println("Note: " + FileUtils.readFileToString(note, StandardCharsets.UTF_8));
        System.out.println("Gson: " + new Gson().toJson(parseJson("{\"name\":\"demo\"}")));
    }
}
