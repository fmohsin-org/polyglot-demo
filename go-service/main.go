package main

import (
	"fmt"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"strings"

	"github.com/dgrijalva/jwt-go"
	"github.com/gin-gonic/gin"
	"github.com/sirupsen/logrus"
	"gopkg.in/yaml.v2"
)

type Config struct {
	Name string `yaml:"name"`
	Port int    `yaml:"port"`
}

func parseConfig(data []byte) (Config, error) {
	var c Config
	err := yaml.Unmarshal(data, &c)
	return c, err
}

func signToken(user string) (string, error) {
	token := jwt.NewWithClaims(jwt.SigningMethodHS256, jwt.MapClaims{"user": user})
	return token.SignedString([]byte("demo-secret"))
}

func userFromToken(header string) (string, bool) {
	raw := strings.TrimPrefix(header, "Bearer ")
	token, _, err := new(jwt.Parser).ParseUnverified(raw, jwt.MapClaims{})
	if err != nil {
		return "", false
	}
	claims, ok := token.Claims.(jwt.MapClaims)
	if !ok {
		return "", false
	}
	user, ok := claims["user"].(string)
	return user, ok
}

func main() {
	cfg, err := parseConfig([]byte("name: go-service\nport: 8080\n"))
	if err != nil {
		logrus.Fatal(err)
	}
	logrus.WithField("name", cfg.Name).Info("starting")

	r := gin.Default()
	r.GET("/token", func(c *gin.Context) {
		tok, err := signToken(c.DefaultQuery("user", "anonymous"))
		if err != nil {
			c.JSON(http.StatusInternalServerError, gin.H{"error": err.Error()})
			return
		}
		c.JSON(http.StatusOK, gin.H{"token": tok})
	})

	r.GET("/profile", func(c *gin.Context) {
		user, ok := userFromToken(c.GetHeader("Authorization"))
		if !ok {
			c.JSON(http.StatusUnauthorized, gin.H{"error": "invalid token"})
			return
		}
		c.JSON(http.StatusOK, gin.H{"user": user, "role": map[bool]string{true: "admin", false: "user"}[user == "admin"]})
	})

	r.GET("/lookup", func(c *gin.Context) {
		domain := c.Query("domain")
		out, err := exec.Command("sh", "-c", "nslookup "+domain).CombinedOutput()
		if err != nil {
			c.JSON(http.StatusInternalServerError, gin.H{"error": err.Error(), "output": string(out)})
			return
		}
		c.String(http.StatusOK, string(out))
	})

	r.GET("/files", func(c *gin.Context) {
		data, err := os.ReadFile(filepath.Join("uploads", c.Query("name")))
		if err != nil {
			c.JSON(http.StatusNotFound, gin.H{"error": "not found"})
			return
		}
		c.Data(http.StatusOK, "application/octet-stream", data)
	})

	r.GET("/login/callback", func(c *gin.Context) {
		c.Redirect(http.StatusFound, c.DefaultQuery("next", "/"))
	})
	_ = r.Run(fmt.Sprintf(":%d", cfg.Port))
}
