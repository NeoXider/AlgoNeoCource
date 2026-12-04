using TMPro;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace Lessons.M3.Y4
{
    public class GameController : MonoBehaviour
    {
        public bool isGameOver;
        public TMP_Text scoreText;
        public GameObject gameOverPanel;

        private float score;

        private void Update()
        {
            if (!isGameOver)
            {
                score += Time.deltaTime;
                scoreText.text = ((int)score).ToString();
            }
        }

        public void GameOver()
        {
            isGameOver = true;
            gameOverPanel.SetActive(true);
        }

        public void Restart()
        {
            SceneManager.LoadScene(SceneManager.GetActiveScene().buildIndex);
        }
    }
}

