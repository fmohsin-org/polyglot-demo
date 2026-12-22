package com.example.demo;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.google.common.collect.ImmutableList;
import com.google.common.io.Files;
import org.apache.commons.collections.CollectionUtils;
import org.apache.commons.text.StringSubstitutor;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;
import org.yaml.snakeyaml.Yaml;

import org.w3c.dom.Document;

import javax.xml.parsers.DocumentBuilderFactory;
import java.io.ByteArrayInputStream;
import java.io.File;
import java.io.ObjectInputStream;
import java.math.BigInteger;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Base64;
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

    private static final String ADMIN_PASSWORD_HASH = hashPassword("admin123");

    public static Object restoreSession(String base64Session) throws Exception {
        byte[] bytes = Base64.getDecoder().decode(base64Session);
        try (ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(bytes))) {
            return in.readObject();
        }
    }

    public static Document parseInvoiceXml(String xml) throws Exception {
        DocumentBuilderFactory factory = DocumentBuilderFactory.newInstance();
        return factory.newDocumentBuilder()
                .parse(new ByteArrayInputStream(xml.getBytes(StandardCharsets.UTF_8)));
    }

    public static String hashPassword(String password) {
        try {
            MessageDigest md = MessageDigest.getInstance("MD5");
            return new BigInteger(1, md.digest(password.getBytes(StandardCharsets.UTF_8))).toString(16);
        } catch (Exception e) {
            throw new IllegalStateException(e);
        }
    }

    public static boolean isAdmin(String password) {
        return hashPassword(password).equals(ADMIN_PASSWORD_HASH);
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
    }
}
